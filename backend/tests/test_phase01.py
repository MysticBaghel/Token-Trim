"""Engine tests on synthetic prices, so real price updates do not break them."""
from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from app.engine.eligibility import QUALITY
from app.engine.optimizer import optimize, optimize_line
from app.main import app
from app.registry.loader import MODELS
from app.schemas.workload import Line, Workload

TASK = 'code generation'


def model(model_id, price_in, price_out, **extra):
    base = {'id': model_id, 'input': price_in, 'output': price_out, 'cache': None,
            'batch': None, 'peak': None, 'context': 1_000_000, 'max_output': 100_000,
            'verified_on': '2026-12-18','source': 'synthetic'}
    return base | extra


@pytest.fixture(autouse=True)
def synthetic(monkeypatch):
    models = [
        model('t/big', '10', '10', cache='1', cache_write='20',
              batch={'input': '5', 'output': '5', 'cache': '0.5', 'cache_write': '10'}),
        model('t/mid', '2', '2'),
        model('t/weak', '1', '1'),
        model('t/unknown', '0.1', '0.1'),
        model('t/tiered', '1', '1',
              long_context={'above': 1000, 'input': '3', 'output': '3', 'cache': None,
                            'batch': None}),
    ]
    tiers = {'t/big': ('frontier', 80), 't/mid': ('adequate', 50), 't/weak': ('basic', 20)}
    for m in models:
        monkeypatch.setitem(MODELS, m['id'], m)
    for model_id in list(MODELS):
        monkeypatch.delitem(QUALITY['models'], model_id, raising=False)
    for model_id, (tier, score) in tiers.items():
        entry = {TASK: {'tier': tier, 'score': score, 'sources': ['synthetic']}}
        monkeypatch.setitem(QUALITY['models'], model_id, entry)


BASE = dict(model_id='t/big', monthly_requests=1000, input_tokens=1000,
            output_tokens=1000, task=TASK)


def run(**kw):
    return optimize_line(Line(**(BASE | kw)))


@pytest.mark.parametrize('quality,expected', [
    ('must_stay_frontier', 't/big'),
    ('good_enough', 't/mid'),
    ('cheapest_that_works', 't/weak'),
])
def test_quality_based_replacement(quality, expected):
    assert run(quality=quality)['recommended_models'] == [expected]


def test_unverified_model_never_recommended():
    result = run(quality='basic')
    assert result['rejected_models']['t/unknown'] == 'Task quality not verified'
    assert 't/unknown' not in [a['model_id'] for a in result['alternatives']]


def test_unverified_task_keeps_current_model():
    assert run(task='chat')['recommended_models'] == ['t/big']


def test_long_context_tier():
    short = run(model_id='t/tiered', task='chat', input_tokens=1000)
    long = run(model_id='t/tiered', task='chat', input_tokens=1001)
    assert short['baseline'] == D(2)
    assert long['baseline'] == D('6.003')


def test_cache_write_premium_is_never_forced():
    result = run(task='chat', repeated_prefix_share=1, cache_hit_share=0)
    assert result['optimized'] == result['baseline']
    assert result['scenario']['cache'] is False


def test_cache_and_batch_stack_without_double_counting():
    result = run(task='chat', repeated_prefix_share=1, cache_hit_share=1,
                 batch_eligible_share=1)
    assert result['baseline'] == D(20)
    assert result['optimized'] == D('5.5')
    assert sum(result['scenario']['waterfall'].values()) == D('14.5')


def test_already_efficient_workload():
    result = run(model_id='t/weak', quality='basic', task='chat')
    assert result['monthly_savings'] == 0
    assert result['recommendation'].startswith('Keep')


def test_existing_discounts_are_not_claimed_again():
    result = run(task='chat', batch_eligible_share=1, currently_batched=True)
    assert result['baseline'] == D(10)
    assert result['monthly_savings'] == 0


def test_routing():
    result = run(easy_share='0.5', validated_easy_models=['t/weak'], quality='frontier')
    assert result['scenario']['kind'] == 'routing'
    assert result['optimized'] == D(11)


def test_frontier_is_not_auto_routed():
    assert run(easy_share='0.5', quality='frontier')['scenario']['kind'] == 'unchanged'


def test_multiple_lines_add_up():
    result = optimize(Workload(lines=[BASE, BASE | {'monthly_requests': 2000}]))
    assert result['baseline'] == D(60)
    assert result['monthly_savings'] == sum(x['monthly_savings'] for x in result['lines'])
    assert sum(result['savings_by_lever'].values()) == result['monthly_savings']
    assert result['annual_savings'] == result['monthly_savings'] * 12


@pytest.mark.parametrize('bad', [
    {'cache_hit_share': 2},
    {'input_tokens': 1.5},
    {'quality': 'best'},
    {'unknown_field': 1},
    {'validated_alternatives': ['nope']},
    {'input_tokens': 1_000_000},
])
def test_invalid_input_returns_422(bad):
    response = TestClient(app).post('/api/v1/calculate', json={'lines': [BASE | bad]})
    assert response.status_code == 422


def test_api_response_shape():
    body = TestClient(app).post('/api/v1/calculate', json={'lines': [BASE]}).json()
    assert {'registry_version', 'quality_registry_version', 'baseline', 'optimized',
            'monthly_savings', 'annual_savings', 'savings_percentage', 'savings_by_lever',
            'hypothetical_commitment_savings', 'assumptions', 'lines'} <= body.keys()
    assert {'recommendation', 'recommended_models', 'scenario', 'alternatives',
            'pricing_sources'} <= body['lines'][0].keys()
    assert body['lines'][0]['alternatives'][0]['benchmark_sources'] == ['synthetic']
