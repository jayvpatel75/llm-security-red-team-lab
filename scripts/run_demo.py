"""Start a single-process, loopback-only demo with ephemeral credentials."""
import logging
import os
from pathlib import Path
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from waitress import serve
from secure_app import create_app


def main():
    os.environ.setdefault("APP_SECRET_KEY", secrets.token_urlsafe(48))
    for role in ("VIEWER", "ADMIN"):
        os.environ.setdefault(f"{role}_PASSWORD", secrets.token_urlsafe(24))
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    app = create_app()
    print("LOCAL EDUCATIONAL DEMO | http://127.0.0.1:8001", flush=True)
    print("Temporary credentials (do not include these in evidence):", flush=True)
    print("viewer:", os.environ["VIEWER_PASSWORD"], flush=True)
    print("admin:", os.environ["ADMIN_PASSWORD"], flush=True)
    serve(app, host="127.0.0.1", port=8001, threads=4, max_request_body_size=8192,
          max_request_header_size=8192, connection_limit=30, channel_timeout=30,
          clear_untrusted_proxy_headers=True)


if __name__ == "__main__":
    main()
