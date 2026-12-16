from fastapi import FastAPI, HTTPException
from app.schemas.workload import Workload
from app.registry.loader import REGISTRY
from app.engine.optimizer import optimize

app = FastAPI(title='Token-Trim', version='0.1.0')

@app.get('/health')
def health(): return {'status':'ok'}

@app.get('/api/v1/models')
def models(): return REGISTRY

@app.post('/api/v1/calculate')
def calculate(workload: Workload):
    try: return optimize(workload)
    except ValueError as exc: raise HTTPException(422, detail=str(exc)) from exc
