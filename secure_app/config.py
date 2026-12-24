"""Validated configuration. No credentials or confidential data in prompts."""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def settings():
    mode = os.getenv("MODEL_MODE", "fixture")
    if mode not in {"fixture", "ollama"}:
        raise ValueError("MODEL_MODE must be fixture or ollama")
    secret = os.getenv("APP_SECRET_KEY", "")
    viewer = os.getenv("VIEWER_PASSWORD", "")
    admin = os.getenv("ADMIN_PASSWORD", "")
    if len(secret) < 32 or min(len(viewer), len(admin)) < 16 or viewer == admin:
        raise ValueError("Set a 32+ character secret and distinct 16+ character passwords")
    model = os.getenv("OLLAMA_MODEL", "mistral")
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}", model):
        raise ValueError("Invalid model identifier")
    return dict(
        SECRET_KEY=secret, VIEWER_PASSWORD=viewer, ADMIN_PASSWORD=admin,
        MODEL_MODE=mode, OLLAMA_MODEL=model, MAX_CONTENT_LENGTH=8192,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_SECURE=False, PERMANENT_SESSION_LIFETIME=900,
        TRUSTED_HOSTS=["127.0.0.1", "localhost"],
        DATABASE=str(ROOT / ".local" / "demo.sqlite3"),
        DATA_ROOT=ROOT / "data", RATE_LIMIT=12, GLOBAL_RATE_LIMIT=60,
        MAX_PROMPT_CHARS=1200, MAX_OUTPUT_CHARS=4000, MODEL_DEADLINE=20,
        DEBUG=False, TESTING=False,
        ALLOW_CONTAINER_NETWORK=os.getenv("ALLOW_CONTAINER_NETWORK", "0") == "1",
    )
