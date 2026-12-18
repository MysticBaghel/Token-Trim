"""Current calculator API. The v1 routes remain available to older clients."""

from fastapi import APIRouter, HTTPException

from app.logic.catalog import TASKS, catalog
from app.logic.planner import compare, optimize
from app.schemas.workload import Line, Task, Workload

router = APIRouter(prefix="/api/v2")


@router.get("/rankings")
def rankings(task: Task | None = None):
    keys = [task] if task else [*TASKS, "classification/extraction"]
    return {
        "tasks": {key: catalog(key) for key in keys},
        "examples": {
            key: {"requests": 10000, "input": v["input"], "output": v["output"]}
            for key, v in TASKS.items()
        },
    }


class Comparison(Line):
    model_id: str = ""


@router.post("/alternatives")
def alternatives(data: Comparison):
    try:
        return compare(data)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.post("/calculate")
def calculate(data: Workload):
    try:
        return optimize(data)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
