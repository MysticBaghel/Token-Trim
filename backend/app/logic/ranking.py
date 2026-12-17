"""Cost-performance ranking for the model registry.

The ranking is intentionally simple and deterministic: a model's benchmark score
is divided by its blended list price (3 input tokens to 1 output token, matching
the workload shapes this tool sees most often). Workload-specific costs, caching,
batch discounts and peak pricing are calculated by the optimizer instead.
"""
from decimal import Decimal as D

from app.logic.eligibility import QUALITY, get_quality
from app.registry.loader import MODELS

INPUT_WEIGHT = D(3)
OUTPUT_WEIGHT = D(1)
SUPPORTED_TIERS = {t for t, value in QUALITY['tiers'].items() if value > 0}


def blended_cost(model: dict) -> D:
    """Standard short-context list price for a 3:1 input/output mix."""
    return INPUT_WEIGHT * D(model['input']) + OUTPUT_WEIGHT * D(model['output'])


def value_score(model: dict, score: float | None) -> D | None:
    if score is None:
        return None
    cost = blended_cost(model)
    return round(D(str(score)) / cost, 2) if cost else None


def rankings_for_task(task: str) -> list[dict]:
    """Every registry model for a task, ranked when quality evidence exists."""
    rows = []
    for model_id, model in MODELS.items():
        evidence = get_quality(model_id, task) or {}
        tier = evidence.get('tier', 'unverified')
        score = evidence.get('score')
        supported = tier in SUPPORTED_TIERS and score is not None and bool(evidence.get('sources'))
        rows.append({
            'model_id': model_id,
            'provider': model.get('provider', 'unknown'),
            'quality_tier': tier,
            'performance_score': score,
            'input_price': D(model.get('input', '0')),
            'output_price': D(model.get('output', '0')),
            'blended_cost_per_million': blended_cost(model),
            'value_score': value_score(model, score) if supported else None,
            'rank': None,
            'performance_rank': None,
            'cost_rank': None,
            'pricing_source': model.get('source'),
            'benchmark_sources': evidence.get('sources', []),
            'benchmark_reason': evidence.get('reason', 'No task-specific benchmark evidence.'),
        })

    cost_order = sorted(enumerate(rows), key=lambda pair: (
        pair[1]['blended_cost_per_million'], pair[1]['model_id']))
    for rank, (index, _) in enumerate(cost_order, start=1):
        rows[index]['cost_rank'] = rank

    ranked = [row for row in rows if row['value_score'] is not None]
    performance_order = sorted(ranked, key=lambda row: (-row['performance_score'], row['model_id']))
    for rank, row in enumerate(performance_order, start=1):
        row['performance_rank'] = rank
    value_order = sorted(ranked, key=lambda row: (
        -row['value_score'], -row['performance_score'], row['model_id']))
    for rank, row in enumerate(value_order, start=1):
        row['rank'] = rank
    rows.sort(key=lambda row: (row['rank'] is None, row['rank'] or 0,
                               row['blended_cost_per_million'], row['model_id']))
    return rows


def all_rankings() -> dict:
    return {
        'method': {
            'name': 'benchmark points per blended dollar',
            'blended_cost': ('3 x input + 1 x output, standard short-context '
                             'list prices per 1M tokens'),
            'value_score': 'benchmark score divided by blended cost per 1M tokens',
            'ordering': ('higher value score first; ties break on higher '
                         'performance then lower cost'),
            'note': ('Workload-specific costs and cache/batch discounts are calculated '
                     'by the optimizer. Models without task evidence or with an '
                     'unsupported tier are listed but not ranked.'),
        },
        'tasks': {task: rankings_for_task(task) for task in QUALITY['tasks']},
    }


def rank_map(task: str) -> dict[str, dict]:
    return {row['model_id']: row for row in rankings_for_task(task)}
