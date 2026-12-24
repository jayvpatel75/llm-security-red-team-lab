"""Capture only allowlisted headers from the user's local secure demo."""
import json
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]


def main():
    with requests.Session() as client:
        client.trust_env = False
        response = client.get("http://127.0.0.1:8001/", timeout=3, allow_redirects=False)
    response.raise_for_status()
    names = ["Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Permissions-Policy", "Cache-Control", "X-Request-ID"]
    result = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "url": "http://127.0.0.1:8001/", "status": response.status_code, "headers": {name: response.headers.get(name) for name in names}, "cookie_value": "deliberately not captured"}
    (ROOT / "evidence/secure/test-results/http-headers.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
