from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Line(BaseModel):
    model_config = ConfigDict(extra='forbid')

    model_id: str
    monthly_requests: int = Field(ge=0, le=10**9, strict=True)
    input_tokens: int = Field(ge=0, le=1_050_000, strict=True)
    output_tokens: int = Field(ge=0, le=1_050_000, strict=True)
    task: Literal['chat', 'classification/extraction', 'summarisation',
                  'code generation', 'RAG/Q&A', 'agentic/multi-step']
    quality: Literal['frontier', 'adequate', 'basic', 'must_stay_frontier',
                     'good_enough', 'cheapest_that_works'] = 'adequate'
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
    model_config = ConfigDict(extra='forbid')

    lines: list[Line] = Field(min_length=1, max_length=20)
