from decimal import Decimal as D
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.workload import Line
from app.engine.optimizer import optimize_line
from app.engine.eligibility import QUALITY


@pytest.fixture(autouse=True)
def isolate_pricing_tests(monkeypatch):
    monkeypatch.setitem(QUALITY, "models", {})


client=TestClient(app)
BASE=dict(model_id='deepseek/deepseek-flash',monthly_requests=1000000,input_tokens=1000,output_tokens=100,task='chat')
def run(**kw): return optimize_line(Line(**(BASE|kw)))
def test_baseline(): assert run()['baseline']==D(420)
def test_offpeak(): assert run(peak_share=0)['baseline']==D(210)
def test_cache(): assert run(repeated_prefix_share=1,cache_hit_share=1)['optimized']==D(126)
def test_conservation():
    r=run(repeated_prefix_share='.5',cache_hit_share=1); assert sum(r['scenario']['waterfall'].values())==r['monthly_savings']
def test_no_unvalidated_switch(): assert run()['scenario']['kind']=='unchanged'
def test_zero(): assert run(monthly_requests=0)['annual_savings']==0
def test_unknown():
    with pytest.raises(ValueError): run(model_id='unknown')
def test_negative(): assert client.post('/api/v1/calculate',json={'lines':[BASE|{'monthly_requests':-1}]}).status_code==422
def test_health(): assert client.get('/health').status_code==200
def test_api(): assert client.post('/api/v1/calculate',json={'lines':[BASE]}).status_code==200
def test_batch():
    r=run(model_id='google/gemini-4-carbon',batch_eligible_share=1); assert r['optimized']==r['baseline']/2
def test_routing():
    r=run(model_id='deepseek/deepseek-v4-pro',easy_share='.5',validated_easy_models=['deepseek/deepseek-flash']); assert r['scenario']['kind']=='routing'
