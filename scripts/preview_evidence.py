"""Render existing evidence for legible screenshots; not a production app route."""
import html
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".local/evidence-preview"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    renderer = MarkdownIt("commonmark", {"html": False}).enable("table")
    css = "body{max-width:1100px;margin:45px auto;padding:0 28px;font:16px/1.6 system-ui;color:#203047;background:#f5f7fa}h1,h2,h3{color:#102b36}h1{font-size:40px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #b6c8d0;padding:10px;text-align:left}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#10212b;color:#e6f5ec;padding:22px;border-radius:9px}img{max-width:100%}code{font-size:13px}.label{color:#3e665b;font-size:12px;letter-spacing:.1em}a{color:#146954}"
    def page(name, title, content):
        (OUT / name).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css}</style></head><body><p class="label">LOCAL EVIDENCE PREVIEW · RECORDED ARTIFACTS</p>{content}</body></html>', encoding="utf-8")
    for source, name in [("README.md", "readme.html"), ("SECURITY_ASSESSMENT.md", "assessment.html")]:
        text = (ROOT / source).read_text(encoding="utf-8")
        # Overview is a recorded image in a separate folder; use a local preview copy.
        text = text.replace("evidence/secure/screenshots/01-secure-overview.jpg", "overview.jpg")
        page(name, source, renderer.render(text))
    shot = ROOT / "evidence/secure/screenshots/01-secure-overview.jpg"
    if shot.exists():
        (OUT / "overview.jpg").write_bytes(shot.read_bytes())
    text = (ROOT / "evidence/secure/test-results/pytest.txt").read_text(encoding="utf-8-sig")
    environment = (ROOT / "evidence/secure/test-results/environment-checks.json").read_text(encoding="utf-8")
    page("tests.html", "Recorded defensive test results", "<h1>Defensive controls: validation results</h1><p>Actual local pytest output. Fixture mode and mocked providers; no live model.</p><h2>pytest.txt</h2><pre>" + html.escape(text) + "</pre><h2>Environment checks</h2><pre>" + html.escape(environment) + "</pre>")
    headers = (ROOT / "evidence/secure/test-results/http-headers.json").read_text(encoding="utf-8")
    page("headers.html", "Recorded local response headers", "<h1>Security headers</h1><p>Recorded from an actual loopback HTTP response. Cookie values excluded.</p><pre>" + html.escape(headers) + "</pre>")
    server = ThreadingHTTPServer(("127.0.0.1", 8002), partial(SimpleHTTPRequestHandler, directory=str(OUT)))
    print("Evidence previews: http://127.0.0.1:8002/tests.html", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
