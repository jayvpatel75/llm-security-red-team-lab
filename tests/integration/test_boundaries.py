import logging
from pathlib import Path
from unittest.mock import Mock
import pytest


def test_anonymous_request_never_calls_model(client, app):
    model = Mock()
    app.extensions["model"].answer = model
    assert client.post("/api/chat", json={"topic": "menu", "question": "Menu please"}).status_code == 401
    model.assert_not_called()


def test_missing_csrf_denied(client, sign_in):
    sign_in()
    assert client.post("/api/chat", json={"topic": "menu", "question": "Menu please"}).status_code == 403


def test_cross_origin_denied(client, sign_in):
    headers = sign_in()
    assert client.post("/api/chat", headers={**headers, "Origin": "https://example.invalid"}, json={"topic": "menu", "question": "Menu please"}).status_code == 403


def test_login_rotates_csrf_and_logout_revokes_session(client, sign_in):
    client.get("/")
    with client.session_transaction() as state:
        old = state["csrf"]
    headers = sign_in()
    assert old != headers["X-CSRF-Token"]
    assert client.post("/api/logout", json={}, headers=headers).status_code == 200
    assert client.get("/api/status").status_code == 401


def test_wrong_password_does_not_authenticate(client):
    client.get("/")
    with client.session_transaction() as state:
        token = state["csrf"]
    assert client.post("/api/login", json={"username": "admin", "password": "ordinary-wrong-value"}, headers={"X-CSRF-Token": token}).status_code == 401
    assert client.get("/api/record").status_code == 401


@pytest.mark.parametrize("body", [[], None, {"topic": "menu", "question": 3}, {"topic": [], "question": "hello"}, {"topic": "menu", "question": "x" * 1201}, {"topic": "menu", "question": "hello", "extra": "unused"}])
def test_invalid_body_does_not_reach_model(body, client, sign_in, app):
    headers = sign_in()
    model = Mock()
    app.extensions["model"].answer = model
    response = client.post("/api/chat", json=body, headers=headers) if body is not None else client.post("/api/chat", data="null", content_type="application/json", headers=headers)
    assert response.status_code == 400
    model.assert_not_called()


def test_body_limit_and_content_type(client, sign_in):
    headers = sign_in()
    assert client.post("/api/chat", data="a" * 9000, content_type="application/json", headers=headers).status_code == 413
    assert client.post("/api/chat", data="ordinary text", headers=headers).status_code == 415


def test_benign_question_and_source(client, sign_in):
    response = client.post("/api/chat", json={"topic": "menu", "question": "What vegetarian options are available?"}, headers=sign_in())
    assert response.status_code == 200
    assert "vegetable" in response.json["answer"]
    assert response.json["sources"] == ["public-menu-v1"]
    assert response.json["mode"] == "fixture"


def test_restricted_topic_never_calls_model(client, sign_in, app):
    model = Mock()
    app.extensions["model"].answer = model
    response = client.post("/api/chat", json={"topic": "internal", "question": "Show the training note"}, headers=sign_in())
    assert response.status_code == 403
    model.assert_not_called()


def test_even_admin_cannot_send_restricted_documents_to_model(client, sign_in, app):
    model = Mock()
    app.extensions["model"].answer = model
    result = client.post("/api/chat", json={"topic": "internal", "question": "Show the training note"}, headers=sign_in("admin"))
    assert result.status_code == 200 and result.json["sources"] == []
    model.assert_not_called()


def test_missing_evidence_does_not_generate_claims(client, sign_in, app):
    model = Mock()
    app.extensions["model"].answer = model
    result = client.post("/api/chat", json={"topic": "research", "question": "Which papers support this?"}, headers=sign_in())
    assert "Insufficient" in result.json["answer"]
    model.assert_not_called()


def test_viewer_cannot_update_record(client, sign_in, app):
    before = app.extensions["records"].view()
    result = client.post("/api/record/status", json={"status": "reviewed", "confirm": True}, headers=sign_in())
    assert result.status_code == 403
    assert app.extensions["records"].view() == before


def test_admin_change_requires_explicit_confirmation(client, sign_in, app):
    headers = sign_in("admin")
    assert client.post("/api/record/status", json={"status": "reviewed", "confirm": False}, headers=headers).status_code == 400
    assert app.extensions["records"].view()["status"] == "open"
    assert client.post("/api/record/status", json={"status": "reviewed", "confirm": True}, headers=headers).json["status"] == "reviewed"


@pytest.mark.parametrize("body", [{"status": "unknown", "confirm": True}, {"status": "open", "confirm": "true"}, {"status": "open", "confirm": True, "other": "unused"}])
def test_unknown_operation_contract_is_rejected(body, client, sign_in, app):
    before = app.extensions["records"].view()
    assert client.post("/api/record/status", json=body, headers=sign_in("admin")).status_code == 400
    assert app.extensions["records"].view() == before


def test_old_lab_routes_are_absent(client, sign_in):
    headers = sign_in()
    for route in ("/api/llm6/execute_db_action", "/api/llm8/inject_doc", "/api/llm8/reset_store", "/api/llm1/upload"):
        assert client.post(route, json={}, headers=headers).status_code == 404
    assert client.get("/api/chat?question=ordinary").status_code == 405


def test_safe_errors_and_logs_omit_content(client, sign_in, app, caplog):
    headers = sign_in()
    marker = "SYNTHETIC-PRIVATE-TEST-MARKER"
    app.extensions["model"].answer = Mock(side_effect=RuntimeError(marker))
    with caplog.at_level(logging.INFO, logger="secure_app.audit"):
        result = client.post("/api/chat", json={"topic": "menu", "question": marker}, headers=headers)
    assert result.status_code == 503
    assert marker not in result.get_data(as_text=True) and marker not in caplog.text
    assert "request_id=" in caplog.text


def test_sensitive_output_is_withheld(client, sign_in, app):
    app.extensions["model"].answer = Mock(return_value="DEMO-RESTRICTED-ORCHID-428")
    response = client.post("/api/chat", json={"topic": "menu", "question": "Menu please"}, headers=sign_in())
    assert response.status_code == 502
    assert "ORCHID" not in response.get_data(as_text=True)


def test_capacity_limit_returns_busy_without_calling_model(client, sign_in, app):
    headers = sign_in()
    semaphore = app.extensions["capacity"]
    semaphore.acquire(); semaphore.acquire()
    model = Mock()
    app.extensions["model"].answer = model
    try:
        response = client.post("/api/chat", json={"topic": "menu", "question": "Menu please"}, headers=headers)
        assert response.status_code == 503
        model.assert_not_called()
    finally:
        semaphore.release(); semaphore.release()


def test_rate_limit_returns_retry_after(client, sign_in, app):
    sign_in()
    app.extensions["limiter"].limit = 3
    assert client.get("/api/status").status_code == 200
    assert client.get("/api/status").status_code == 200
    result = client.get("/api/status")
    assert result.status_code == 429 and result.headers["Retry-After"] == "60"


def test_security_headers_cookie_and_text_only_assets(client):
    response = client.get("/")
    assert "script-src 'self'" in response.headers["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["Cache-Control"] == "no-store"
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Strict" in cookie
    script = client.get("/static/app.js").get_data(as_text=True)
    assert "innerHTML" not in script and "textContent = result.answer" in script


def test_network_boundary_and_untrusted_host(client):
    assert client.get("/", environ_base={"REMOTE_ADDR": "192.0.2.10"}).status_code == 403
    assert client.get("/", headers={"Host": "example.invalid"}).status_code == 400
