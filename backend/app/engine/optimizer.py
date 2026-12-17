"""Compatibility shim for the old engine import path.

The active calculation strategy is selected in app.logic.config. New code should
import app.logic.get_engine() instead of these functions.
"""
from app.logic import get_engine
from app.logic.pricing import (
    COMMITMENT_DISCOUNT,
    MILLION,
    cost,
    fits,
    mix_cost,
    rank,
    scenarios_for,
)
from app.logic.strategies.cost_first import explain, percentage, quality_info, trade_off


def optimize_line(line):
    return get_engine().optimize_line(line)


def optimize(workload):
    return get_engine().optimize(workload)


__all__ = ['COMMITMENT_DISCOUNT', 'MILLION', 'cost', 'explain', 'fits', 'mix_cost',
           'optimize', 'optimize_line', 'percentage', 'quality_info', 'rank',
           'scenarios_for', 'trade_off']
