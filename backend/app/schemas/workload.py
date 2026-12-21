from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Task = Literal[
    "chat",
    "classification/extraction",
    "summarisation",
    "code generation",
    "RAG/Q&A",
    "agentic/multi-step",
    "classification",
    "extraction",
    "mathematics",
    "complex reasoning",
    "creative writing",
]


class Usage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    input_multiplier: Decimal = Field(default=1, gt=0, le=100)
    output_multiplier: Decimal = Field(default=1, gt=0, le=100)
    reasoning_tokens: int = Field(default=0, ge=0, le=1050000, strict=True)
    retry_fraction: Decimal = Field(default=0, ge=0, le=10)
    tool_cost_per_request: Decimal = Field(default=0, ge=0, le=10000)
    cache_storage_monthly: Decimal = Field(default=0, ge=0, le=10000000)


class TokenTotals(BaseModel):
    """Observed monthly totals, before rounding per-request averages."""

    model_config = ConfigDict(extra="forbid")
    hits: int = Field(ge=0, le=10**15, strict=True)
    misses: int = Field(ge=0, le=10**15, strict=True)
    output: int = Field(ge=0, le=10**15, strict=True)


class Line(BaseModel):
    measured: TokenTotals | None = None
    model_config = ConfigDict(extra="forbid")

    model_id: str
    monthly_spend: Decimal | None = Field(default=None, ge=0, le=10**12, decimal_places=2)
    monthly_requests: int = Field(ge=0, le=10**9, strict=True)
    input_tokens: int = Field(ge=0, le=1_050_000, strict=True)
    output_tokens: int = Field(ge=0, le=1_050_000, strict=True)
    task: Task
    harness: Literal["general", "Codex", "Claude Code"] = "general"
    reasoning: Literal["auto", "off", "on", "low", "medium", "high", "xhigh", "max"] = "auto"
    required_capabilities: list[
        Literal["tools", "vision", "json", "batch", "structured_output"]
    ] = Field(default_factory=list, max_length=5)
    quality_tolerance: Decimal | None = Field(default=None, ge=0, le=100)
    usage: dict[str, Usage] = Field(default_factory=dict, max_length=30)
    reasoning_tokens: int = Field(default=0, ge=0, le=1050000, strict=True)
    routing_cost_monthly: Decimal = Field(default=0, ge=0, le=10000000)
    fallback_share: Decimal = Field(default=0, ge=0, le=1)
    quality: Literal[
        "frontier", "adequate", "basic", "must_stay_frontier", "good_enough", "cheapest_that_works"
    ] = "adequate"
    repeated_prefix_share: Decimal = Field(default=0, ge=0, le=1)
    batch_eligible_share: Decimal = Field(default=0, ge=0, le=1)
    cache_hit_share: Decimal = Field(default=0, ge=0, le=1)
    peak_share: Decimal = Field(default=1, ge=0, le=1)
    # What the workload already does today, so it is not counted as a new saving.
    currently_cached: bool = False
    currently_batched: bool = False
    validated_alternatives: list[str] = Field(default_factory=list, max_length=30)
    easy_share: Decimal = Field(default=0, ge=0, le=1)
    validated_easy_models: list[str] = Field(default_factory=list, max_length=30)


class Workload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lines: list[Line] = Field(min_length=1, max_length=20)
