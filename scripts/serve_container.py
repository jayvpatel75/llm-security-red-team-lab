from waitress import serve
from secure_app import create_app

# Container network namespace; Compose publishes exclusively on host loopback.
serve(create_app(), host="0.0.0.0", port=8001, threads=4, max_request_body_size=8192,
      max_request_header_size=8192, connection_limit=30, channel_timeout=30,
      clear_untrusted_proxy_headers=True)
