import os
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.api import router as calculator
from app.intake import router as intake_router
from app.logic import ACTIVE_ENGINE, available_engines, get_engine
from app.logic.eligibility import QUALITY
from app.logic.ranking import all_rankings, rankings_for_task
from app.logic.shortlist import compare
from app.registry.loader import REGISTRY
from app.reports import router as reports_router
from app.schemas.workload import Line, Task, Workload

load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)
REGISTRY_TASKS = tuple(QUALITY["tasks"])

app = FastAPI(title="Token-Trim", version="0.1.0")
app.include_router(calculator)
app.include_router(intake_router)
app.include_router(reports_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/models")
def models():
    return REGISTRY


@app.get("/api/v1/logic")
def logic():
    return {"active": ACTIVE_ENGINE, "available": available_engines()}


@app.get("/api/v1/rankings")
def rankings(task: str | None = None):
    if task is not None:
        if task not in REGISTRY_TASKS:
            raise HTTPException(400, detail="Unknown task: " + task)
        return {"task": task, "models": rankings_for_task(task)}
    return all_rankings()


@app.post("/api/v1/calculate")
def calculate(workload: Workload):
    try:
        return get_engine().optimize(workload)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc


class Comparison(BaseModel):
    task: Task
    model_id: str = ""
    monthly_requests: int = Field(gt=0, le=10**9, strict=True)
    input_tokens: int = Field(ge=0, le=1050000, strict=True)
    output_tokens: int = Field(ge=0, le=1050000, strict=True)
    monthly_spend: Decimal | None = Field(default=None, ge=0, le=10**12, decimal_places=2)


@app.post("/api/v1/alternatives")
def alternatives(data: Comparison):
    try:
        return {"shortlist": compare(Line(**data.model_dump()))}
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
