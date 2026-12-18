"""Strategy registry and auto-discovery.

Any module inside ``app.logic.strategies`` that uses ``@register("name")``
becomes switchable immediately. No central import list needs editing.
"""

import importlib
import pkgutil

_ENGINES: dict[str, type] = {}
_DISCOVERED = False


def register(name: str):
    def decorator(cls):
        if not name:
            raise ValueError("Strategy name cannot be empty")
        _ENGINES[name] = cls
        return cls

    return decorator


def discover() -> None:
    global _DISCOVERED
    if _DISCOVERED:
        return
    strategies = importlib.import_module("app.logic.strategies")
    for module in pkgutil.iter_modules(strategies.__path__):
        if module.name.startswith("_"):
            continue
        importlib.import_module(f"{strategies.__name__}.{module.name}")
    _DISCOVERED = True


def engine_class(name: str) -> type:
    discover()
    try:
        return _ENGINES[name]
    except KeyError as exc:
        choices = ", ".join(sorted(_ENGINES)) or "none"
        raise ValueError(f"Unknown calculation strategy: {name}. Available: {choices}") from exc


def available_engines() -> list[str]:
    discover()
    return sorted(_ENGINES)
