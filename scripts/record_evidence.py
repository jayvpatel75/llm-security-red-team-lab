"""Hash the reviewed source snapshot and existing evidence without capturing secrets."""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sources = []
    for folder in ("secure_app", "scripts", "data", "tests/unit", "tests/integration", ".github"):
        sources.extend(p for p in (ROOT / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    sources.extend(ROOT / name for name in ("tests/conftest.py", "pyproject.toml", "requirements.lock", "requirements-dev.lock", "Dockerfile", "compose.yaml", ".dockerignore", ".env.example"))
    source_hashes = {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(sources)}
    snapshot = hashlib.sha256(json.dumps(source_hashes, sort_keys=True).encode()).hexdigest()
    artifacts = []
    paths = list((ROOT / "evidence/secure/screenshots").glob("*.jpg"))
    paths.extend((ROOT / "evidence/secure/test-results").glob("*"))
    paths.append(ROOT / "tests/browser/validation.json")
    for path in sorted(paths):
        if path.suffix == ".jpg" and not path.read_bytes().startswith(b"\xff\xd8"):
            raise ValueError("Expected an actual JPEG screenshot")
        artifacts.append({"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size,
                          "file_modified_at_utc": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()})
    reviewed = {}
    original = Path("J:/llmgoat/LLMGoat")
    for name in ("app/app.py", "app/static/script.js", "app/templates/llm5_chat.html", "app/templates/llm6_chat.html", "Dockerfile", "docker-compose.yml", "app/requirements.txt", "LICENSE"):
        path = original / name
        if path.is_file():
            reviewed[name] = sha(path)
    for path in sorted((original / "app/llms").glob("*/main.py")):
        reviewed[path.relative_to(original).as_posix()] = sha(path)
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    output = {
        "schema_version": 1, "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "portfolio_baseline_commit": git("rev-parse", "HEAD"), "branch": git("branch", "--show-current"),
        "source_snapshot_sha256": snapshot, "source_files": source_hashes,
        "reviewed_original_revision_record": "c2db3957107326b022f53024c0264340d1e53afa",
        "reviewed_original_file_hashes": reviewed,
        "mode": "fixture", "browser_target": "http://127.0.0.1:8001/",
        "acquisition": "Actual connected-browser viewport screenshots; test/header/docs previews explicitly labeled. No image generation or compositing.",
        "artifact_notes": ["02 and 04 intentionally record the same observed response", "09-12 are labeled previews of actual artifacts, not terminal or developer-tools captures", "Source snapshot excludes reports and evidence to avoid self-reference", "Original revision is a local ref record, not a claim of a clean original worktree"],
        "artifacts": artifacts,
        "limitations": ["Live Ollama not run", "Docker engine unavailable; syntax checked only", "Remote CI not executed", "Dependency pins do not include artifact hashes", "Screenshot hashes establish file integrity after recording, not authenticity by themselves"],
    }
    (ROOT / "evidence/secure/manifest.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Recorded {len(artifacts)} artifacts and {len(source_hashes)} source hashes")


if __name__ == "__main__":
    main()
