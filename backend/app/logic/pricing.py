"""Pricing math used by the calculation strategies.

This is the main place to edit if the cost formula itself changes: token
prices, cache writes, batch stacking, peak pricing and long-context tiers.
Everything that is data (prices, limits) stays in registry/models.json.
"""
from decimal import Decimal as D

from app.registry.loader import MODELS, resolve
from app.schemas.workload import Line

MILLION = D(1_000_000)
COMMITMENT_DISCOUNT = D('0.2')  # hypothetical Meterline discount


def fits(m, line: Line) -> bool:
    """Can this model run the request at a price we know? Unknown limits pass here."""
    context_ok = m['context'] is None or line.input_tokens + line.output_tokens <= m['context']
    output_ok = m['max_output'] is None or line.output_tokens <= m['max_output']
    price_ok = m.get('pricing_input_cap') is None or line.input_tokens <= m['pricing_input_cap']
    return context_ok and output_ok and price_ok


def rates_for(m, line: Line):
    """Pick the price tier for this prompt size."""
    long = m.get('long_context')
    return long if long and line.input_tokens > long['above'] else m


def request_cost(rate, line: Line, cache: bool):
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


def cost(m, line: Line, cache: bool = False, batch: bool = False):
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


def mix_cost(parts, line: Line, cache: bool, batch: bool):
    return sum((share * cost(m, line, cache, batch) for m, share in parts), D(0))


def scenarios_for(parts, kind, line: Line):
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
