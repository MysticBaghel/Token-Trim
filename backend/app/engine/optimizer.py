"""Deterministic cost engine. All money is Decimal; no LLM calls."""
from decimal import Decimal as D

from app.engine.eligibility import QUALITY, check_eligibility, get_quality
from app.registry.loader import MODELS, REGISTRY, resolve
from app.schemas.workload import Line, Workload

MILLION = D(1_000_000)
COMMITMENT_DISCOUNT = D('0.2')  # hypothetical Meterline discount


def fits(m, line):
    """Can this model run the request at a price we know? Unknown limits pass here."""
    context_ok = m['context'] is None or line.input_tokens + line.output_tokens <= m['context']
    output_ok = m['max_output'] is None or line.output_tokens <= m['max_output']
    price_ok = m.get('pricing_input_cap') is None or line.input_tokens <= m['pricing_input_cap']
    return context_ok and output_ok and price_ok


def rates_for(m, line):
    """Pick the price tier for this prompt size."""
    long = m.get('long_context')
    return long if long and line.input_tokens > long['above'] else m


def request_cost(rate, line, cache):
    """Cost of one request multiplied by one million."""
    price_in = D(rate['input'])
    cacheable = line.repeated_prefix_share if cache and rate.get('cache') else D(0)
    input_price = price_in
    if cacheable:
        hit = line.cache_hit_share
        # A miss on the cacheable prefix pays the write price, if the provider has one.
        write = D(rate.get('cache_write') or rate['input'])
        prefix_price = hit * D(rate['cache']) + (1 - hit) * write
        input_price = (1 - cacheable) * price_in + cacheable * prefix_price
    return line.input_tokens * input_price + line.output_tokens * D(rate['output'])


def cost(m, line, cache=False, batch=False):
    """Monthly USD cost of the whole line on one model."""
    rate = rates_for(m, line)
    standard = request_cost(rate, line, cache)
    if m.get('peak'):
        peak_in, peak_out, peak_cache = m['peak']
        peak_rate = {'input': peak_in, 'output': peak_out, 'cache': peak_cache}
        p = line.peak_share
        standard = (1 - p) * standard + p * request_cost(peak_rate, line, cache)

    total = standard
    if batch and rate.get('batch'):
        b = line.batch_eligible_share
        # Batch rates without cache prices get no cache discount.
        total = (1 - b) * standard + b * request_cost(rate['batch'], line, cache)
    return line.monthly_requests * total / MILLION


def mix_cost(parts, line, cache, batch):
    return sum((share * cost(m, line, cache, batch) for m, share in parts), D(0))


def scenarios_for(parts, kind, line):
    """Every cache/batch combination for one model mix, with its savings split."""
    # Savings are measured in order: model change, then caching, then batch.
    baseline = cost(MODELS[resolve(line.model_id)], line,
                    line.currently_cached, line.currently_batched)
    switched = mix_cost(parts, line, line.currently_cached, line.currently_batched)
    cache_options = (True,) if line.currently_cached else (False, True)
    batch_options = (True,) if line.currently_batched else (False, True)
    results = []
    for cache in cache_options:
        cached = mix_cost(parts, line, cache, line.currently_batched)
        for batch in batch_options:
            final = mix_cost(parts, line, cache, batch)
            waterfall = {
                'replacement': baseline - switched if kind == 'replacement' else D(0),
                'routing': baseline - switched if kind == 'routing' else D(0),
                'caching': switched - cached,
                'batch': cached - final,
            }
            results.append({
                'kind': kind,
                'models': [{'id': m['id'], 'share': share} for m, share in parts],
                'cost': final,
                'cache': cache and final != mix_cost(parts, line, False, batch),
                'batch': batch and final != mix_cost(parts, line, cache, False),
                'waterfall': waterfall,
                'changes': int(kind != 'unchanged') + int(cache != line.currently_cached)
                + int(batch != line.currently_batched),
            })
    return results


def rank(scenario):
    return scenario['cost'], scenario['changes'], str(scenario['models'])


def quality_info(model_id, task):
    evidence = get_quality(model_id, task) or {}
    return {
        'quality_tier': evidence.get('tier', 'unverified'),
        'benchmark_score': evidence.get('score'),
        'quality_reason': evidence.get('reason', 'No task-specific evidence.'),
        'benchmark_sources': evidence.get('sources', []),
    }


def trade_off(current_id, model_id, task):
    old = get_quality(current_id, task)
    new = get_quality(model_id, task)
    if not old or not new:
        return 'No comparable benchmark evidence. Test on your own prompts.'
    gap = round(new['score'] - old['score'], 2)
    return f'{gap:+} benchmark points versus the current model. Test before migrating.'


def percentage(savings, baseline):
    return round(savings / baseline * 100, 2) if baseline else D(0)


def explain(best, savings):
    if savings <= 0:
        return 'Keep the current setup. No supported option is cheaper.'
    steps = []
    names = ', '.join(part['id'] for part in best['models'])
    if best['kind'] == 'replacement':
        steps.append(f'switch to {names}')
    if best['kind'] == 'routing':
        steps.append(f'split traffic between {names}')
    if best['cache']:
        steps.append('use prompt caching')
    if best['batch']:
        steps.append('send eligible requests through the batch API')
    text = ', '.join(steps[:-1]) + ' and ' + steps[-1] if len(steps) > 1 else steps[0]
    return f'{text[:1].upper()}{text[1:]} to save about ${savings:,.2f} per month.'


def optimize_line(line: Line):
    current_id = resolve(line.model_id)
    current = MODELS[current_id]
    if not fits(current, line):
        raise ValueError('Workload exceeds supported context or pricing range')
    validated = {resolve(i) for i in line.validated_alternatives}
    validated_easy = {resolve(i) for i in line.validated_easy_models}
    requirement = line.quality

    # A replacement needs benchmark evidence, or the user's own validation.
    candidates = {}
    rejected = {}
    for model_id, m in MODELS.items():
        if model_id == current_id:
            continue
        ok, reason = check_eligibility(m, line, requirement)
        limits_known = m['context'] is not None and m['max_output'] is not None
        if ok:
            candidates[model_id] = 'benchmark evidence'
        elif model_id in validated and limits_known and fits(m, line):
            candidates[model_id] = 'user-validated for workload'
        else:
            rejected[model_id] = reason

    scenarios = scenarios_for([(current, D(1))], 'unchanged', line)
    alternatives = []
    for model_id, basis in candidates.items():
        options = scenarios_for([(MODELS[model_id], D(1))], 'replacement', line)
        scenarios += options
        best_option = min(options, key=rank)
        alternatives.append({
            'model_id': model_id,
            'standard_cost': cost(MODELS[model_id], line),
            'optimized_cost': best_option['cost'],
            'quality_basis': basis,
            **quality_info(model_id, line.task),
            'trade_off': trade_off(current_id, model_id, line.task),
            'pricing_source': MODELS[model_id]['source'],
        })

    # Routing: only when the user says what share of traffic is easy.
    if line.easy_share:
        easy_ids = set(validated_easy)
        # Easy requests need basic evidence. Frontier workloads are never auto-routed.
        if requirement not in ('frontier', 'must_stay_frontier'):
            easy_ids |= {i for i, m in MODELS.items() if check_eligibility(m, line, 'basic')[0]}
        for model_id in sorted(easy_ids - {current_id}):
            m = MODELS[model_id]
            if fits(m, line) and m['context'] and m['max_output']:
                parts = [(current, 1 - line.easy_share), (m, line.easy_share)]
                scenarios += scenarios_for(parts, 'routing', line)

    baseline = cost(current, line, line.currently_cached, line.currently_batched)
    best = min(scenarios, key=rank)
    savings = baseline - best['cost']
    alternatives.sort(key=lambda a: (a['optimized_cost'], a['model_id']))
    for a in alternatives:
        a['cheaper_than_current'] = a['optimized_cost'] < baseline

    used = {current_id} | {part['id'] for part in best['models']}
    return {
        'model_id': current_id,
        'task': line.task,
        'quality_requirement': requirement,
        'current_model': {**quality_info(current_id, line.task)},
        'recommended_models': [part['id'] for part in best['models']],
        'recommendation': explain(best, savings),
        'baseline': baseline,
        'optimized': best['cost'],
        'monthly_savings': savings,
        'annual_savings': savings * 12,
        'savings_percentage': percentage(savings, baseline),
        'scenario': best,
        'alternatives': alternatives[:3],
        'rejected_models': rejected,
        'hypothetical_commitment_cost': best['cost'] * (1 - COMMITMENT_DISCOUNT),
        'hypothetical_commitment_savings': best['cost'] * COMMITMENT_DISCOUNT,
        'pricing_sources': sorted({MODELS[i]['source'] for i in used}),
    }


def optimize(workload: Workload):
    lines = [optimize_line(line) for line in workload.lines]
    keys = ('baseline', 'optimized', 'monthly_savings', 'annual_savings',
            'hypothetical_commitment_cost', 'hypothetical_commitment_savings')
    totals = {k: sum((line[k] for line in lines), D(0)) for k in keys}
    levers = ('replacement', 'routing', 'caching', 'batch')
    return {
        'registry_version': REGISTRY['version'],
        'quality_registry_version': QUALITY['version'],
        'currency': 'USD',
        'lines': lines,
        **totals,
        'savings_percentage': percentage(totals['monthly_savings'], totals['baseline']),
        'savings_by_lever': {
            k: sum((line['scenario']['waterfall'][k] for line in lines), D(0)) for k in levers
        },
        'assumptions': [
            'Baseline is standard pricing unless you say you already cache or batch.',
            'Replacement models are assumed to use the same token counts.',
            'Cache hit share is your estimate; storage fees are not modeled.',
            'Cache and batch combine only where batch cache prices are published.',
            'DeepSeek defaults to peak pricing.',
            'Routing uses your easy_share; quality on easy requests is not guaranteed.',
            'The 20% commitment discount is hypothetical and not part of optimized cost.',
            'Token costs only: no tools, taxes or regional uplifts.',
        ],
    }
