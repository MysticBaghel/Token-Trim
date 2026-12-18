import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.logic import available_engines, get_engine
from app.logic.registry import register
from app.main import app

BACKEND = Path(__file__).resolve().parents[1]


def test_default_strategy_is_discovered():
    assert 'cost_first' in available_engines()
    engine = get_engine('cost_first')
    assert engine.name == 'cost_first'
    assert callable(engine.optimize)


def test_unknown_strategy_fails_clearly():
    with pytest.raises(ValueError, match='Unknown calculation strategy'):
        get_engine('does-not-exist')


def test_new_registered_strategy_is_selectable_without_changing_existing_ones():
    class ExampleEngine:
        name = 'example'
        label = 'Example strategy'

        def optimize_line(self, line):
            return {'model_id': line.model_id}

        def optimize(self, workload):
            return {'logic_engine': 'example', 'lines': []}

    register('example')(ExampleEngine)
    engine = get_engine('example')
    assert engine.name == 'example'
    assert engine.optimize(None)['logic_engine'] == 'example'
    assert 'cost_first' in available_engines()


def test_api_reports_active_and_available_strategies():
    response = TestClient(app).get('/api/v1/logic')
    assert response.status_code == 200
    assert response.json()['active'] == 'benchmark_aware'
    assert 'cost_first' in response.json()['available']


def test_calculation_response_names_the_strategy():
    body = {
        'lines': [{
            'model_id': 'openai/gpt-6.3-astra',
            'monthly_requests': 1000,
            'input_tokens': 1000,
            'output_tokens': 300,
            'task': 'chat',
            'quality': 'adequate',
        }]
    }
    response = TestClient(app).post('/api/v1/calculate', json=body)
    assert response.status_code == 200
    assert response.json()['logic_engine'] == 'benchmark_aware'


def test_environment_variable_selects_strategy():
    env = os.environ | {'LOGIC_ENGINE': 'cost_first'}
    result = subprocess.run(
        [sys.executable, '-c', 'from app.logic import get_engine; print(get_engine().name)'],
        cwd=BACKEND, env=env, capture_output=True, text=True, check=True,
    )
    assert result.stdout.strip() == 'cost_first'
