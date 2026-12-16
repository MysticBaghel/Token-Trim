import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.engine.optimizer import optimize
from app.registry.loader import REGISTRY
from app.schemas.workload import Workload

app = FastAPI(title='Token-Trim', version='0.1.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(','),
    allow_methods=['GET', 'POST'],
    allow_headers=['Content-Type'],
)

@app.get('/health')
def health():
    return {'status': 'ok'}

@app.get('/api/v1/models')
def models():
    return REGISTRY

@app.post('/api/v1/calculate')
def calculate(workload: Workload):
    try:
        return optimize(workload)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
