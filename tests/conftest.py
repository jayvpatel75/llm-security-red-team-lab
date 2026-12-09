import pytest
from secure_app import create_app


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", "test-only-signing-key-" * 3)
    monkeypatch.setenv("VIEWER_PASSWORD", "synthetic-viewer-password")
    monkeypatch.setenv("ADMIN_PASSWORD", "synthetic-admin-password")
    monkeypatch.setenv("MODEL_MODE", "fixture")
    monkeypatch.delenv("ALLOW_CONTAINER_NETWORK", raising=False)
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"), "RATE_LIMIT": 100, "GLOBAL_RATE_LIMIT": 200})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sign_in(client):
    def login(role="viewer"):
        client.get("/")
        with client.session_transaction() as state:
            token = state["csrf"]
        result = client.post("/api/login", json={"username": role, "password": f"synthetic-{role}-password"}, headers={"X-CSRF-Token": token})
        assert result.status_code == 200
        return {"X-CSRF-Token": result.json["csrf"]}
    return login
