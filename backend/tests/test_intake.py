import pytest

from app.intake import validate_draft


def test_missing_and_inferred():
    result = validate_draft({'lines': [{'fields': {
        'monthly_requests': 100, 'task': 'chat'}, 'inferred': ['task']}]})
    assert result['lines'][0]['provenance']['task'] == 'inferred'
    assert result['lines'][0]['provenance']['model_id'] == 'missing'


def test_invalid_numeric():
    with pytest.raises(ValueError):
        validate_draft({'lines': [{'fields': {'monthly_requests': -1}}]})


def test_unknown_model():
    assert validate_draft({'lines': [{'fields': {'model_id': 'unknown'}}]})['lines'][0]['warnings']


def test_fraction_normalized_for_browser():
    result = validate_draft({'lines': [{'fields': {'cache_hit_share': '0.5'}}]})
    assert result['lines'][0]['fields']['cache_hit_share'] == 0.5


def test_provider_failure_exposes_status(monkeypatch):
    import httpx
    from fastapi.testclient import TestClient

    from app import intake as module
    from app.main import app

    monkeypatch.setenv('GROQ_API_KEY', 'test-not-real')
    class Client:
        def __init__(self, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, url, **kwargs):
            assert kwargs['json']['response_format']['type'] == 'json_schema'
            return httpx.Response(401, request=httpx.Request('POST', url))
    monkeypatch.setattr(module.httpx, 'AsyncClient', Client)
    with TestClient(app) as client:
        response = client.post('/api/v1/intake', json={'text': 'test'})
    assert response.status_code == 502
    assert '401' in response.json()['detail']


def test_ai_cannot_claim_validation():
    with pytest.raises(ValueError):
        validate_draft({'lines': [{'fields': {'validated_alternatives': ['some-model']}}]})


def test_provider_success(monkeypatch):
    import json

    import httpx
    from fastapi.testclient import TestClient

    from app import intake as module
    from app.main import app

    monkeypatch.setenv('GROQ_API_KEY', 'test-not-real')
    monkeypatch.setenv('GROQ_MODEL', 'openai/gpt-oss-120b')
    class Client:
        def __init__(self, **kwargs): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *args): pass
        async def post(self, url, **kwargs):
            fields = dict.fromkeys(module.FACTS)
            fields.update(model_id='anthropic/claude-opus-5-5', monthly_requests=100000,
                          input_tokens=1000, output_tokens=300, task='summarisation')
            content = json.dumps({'lines': [{'fields': fields, 'inferred': []}]})
            return httpx.Response(200, request=httpx.Request('POST', url), json={
                'choices': [{'finish_reason': 'stop', 'message': {'content': content}}]})
    monkeypatch.setattr(module.httpx, 'AsyncClient', Client)
    with TestClient(app) as client:
        response = client.post('/api/v1/intake', json={'text': 'test'})
    assert response.status_code == 200
    assert response.json()['lines'][0]['provenance']['quality'] == 'missing'
    assert response.json()['lines'][0]['fields']['monthly_requests'] == 100000


def test_prompt_does_not_guess_a_model_from_a_family_name():
    from app.intake import PROMPT

    assert 'Only set model_id when the user names an exact model' in PROMPT
    assert 'return null for model_id instead of guessing' in PROMPT
    assert 'choosing the cheapest known model' in PROMPT
