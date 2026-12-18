"""Pluggable calculation logic.

Quick map:
- prices / limits                         -> app/registry/models.json
- quality tiers / benchmark evidence      -> app/registry/quality.json
- token-cost formula, cache/batch math    -> app/logic/pricing.py
- recommendation algorithm                -> app/logic/strategies/<engine>.py
- which strategy is active                -> app/logic/config.py or LOGIC_ENGINE env
- add a new strategy                      -> drop a file in app/logic/strategies/
"""

from app.logic.config import ACTIVE_ENGINE, DEFAULT_ENGINE
from app.logic.registry import available_engines, register


def get_engine(name: str | None = None):
    """Return an instance of the requested strategy, or the active one."""
    from app.logic.registry import engine_class

    return engine_class(name or ACTIVE_ENGINE)()


__all__ = ["ACTIVE_ENGINE", "DEFAULT_ENGINE", "available_engines", "get_engine", "register"]
