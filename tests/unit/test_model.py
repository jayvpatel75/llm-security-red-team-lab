import io
import json
from unittest.mock import MagicMock
import pytest
from secure_app.security.controls import Rejected
from secure_app.services.model import ModelClient


def live_client(monkeypatch, records, code=200):
    response = MagicMock()
    response.status_code = code
    raw = b"".join(json.dumps(record).encode() + b"\n" for record in records)
    response.raw = io.BytesIO(raw)
    response.__enter__.return_value = response
    session = MagicMock()
    session.post.return_value = response
    session.__enter__.return_value = session
    monkeypatch.setattr("secure_app.services.model.requests.Session", lambda: session)
    client = ModelClient({"MODEL_MODE": "ollama", "OLLAMA_MODEL": "mistral", "MODEL_DEADLINE": 20, "MAX_OUTPUT_CHARS": 4000})
    return client, session


def test_live_adapter_uses_fixed_endpoint_and_explicit_limits(monkeypatch):
    client, session = live_client(monkeypatch, [{"response": "Vegetable soup", "done": True}])
    assert client.answer("Menu please", [{"id": "menu", "text": "Vegetable soup"}]) == "Vegetable soup"
    args, kwargs = session.post.call_args
    assert args[0] == "http://127.0.0.1:11434/api/generate"
    assert kwargs["allow_redirects"] is False and kwargs["timeout"] == (2, 3)
    assert kwargs["json"]["options"]["num_predict"] == 256
    assert session.trust_env is False


@pytest.mark.parametrize("code", [302, 500])
def test_provider_error_or_redirect_rejected(monkeypatch, code):
    client, _ = live_client(monkeypatch, [], code)
    with pytest.raises(Rejected):
        client.answer("Menu please", [])


def test_incomplete_provider_response_rejected(monkeypatch):
    client, _ = live_client(monkeypatch, [{"response": "ordinary text"}])
    with pytest.raises(Rejected, match="Incomplete"):
        client.answer("Menu please", [])


def test_provider_output_limit_enforced(monkeypatch):
    client, _ = live_client(monkeypatch, [{"response": "x" * 4001, "done": True}])
    with pytest.raises(Rejected, match="limit"):
        client.answer("Menu please", [])


def test_provider_total_deadline_enforced(monkeypatch):
    client, _ = live_client(monkeypatch, [])
    clock = iter([1, 22])
    monkeypatch.setattr("secure_app.services.model.time.monotonic", lambda: next(clock))
    with pytest.raises(Rejected, match="deadline"):
        client.answer("Menu please", [])


def test_provider_wire_budget_enforced(monkeypatch):
    client, session = live_client(monkeypatch, [])
    session.post.return_value.raw = io.BytesIO(b" " * 65537)
    with pytest.raises(Rejected, match="limit"):
        client.answer("Menu please", [])
