"""Compatibility shim. Ranking logic now lives in app.logic.ranking."""
from app.logic.ranking import (  # noqa: F401
    INPUT_WEIGHT,
    OUTPUT_WEIGHT,
    all_rankings,
    blended_cost,
    rank_map,
    rankings_for_task,
    value_score,
)

__all__ = ['INPUT_WEIGHT', 'OUTPUT_WEIGHT', 'all_rankings', 'blended_cost',
           'rank_map', 'rankings_for_task', 'value_score']
