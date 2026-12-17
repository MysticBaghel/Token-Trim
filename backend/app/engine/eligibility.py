"""Compatibility shim. Quality-gate logic now lives in app.logic.eligibility."""
from app.logic.eligibility import (  # noqa: F401
    QUALITY,
    REQUIREMENT_ALIASES,
    check_eligibility,
    get_quality,
)

__all__ = ['QUALITY', 'REQUIREMENT_ALIASES', 'check_eligibility', 'get_quality']
