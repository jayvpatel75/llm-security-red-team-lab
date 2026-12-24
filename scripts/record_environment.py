"""Record reproducible local checks without environment secrets or access tokens."""
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    checks = []
    for command in [
        [sys.executable, "-m", "pip", "check"],
        [sys.executable, "-m", "compileall", "-q", "secure_app", "scripts", "tests/unit", "tests/integration"],
        ["docker", "compose", "config", "--no-interpolate", "--quiet"],
        ["git", "diff", "--check"],
    ]:
        try:
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=30)
            display = ["python", *command[1:]] if command[0] == sys.executable else command
            checks.append({"command": display, "exit_code": result.returncode, "output": (result.stdout + result.stderr).strip()})
        except (OSError, subprocess.TimeoutExpired):
            checks.append({"command": command[1:], "exit_code": None, "output": "Check unavailable"})
    target = ROOT / "evidence/secure/test-results/environment-checks.json"
    target.write_text(json.dumps({"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "platform": platform.system(), "python": platform.python_version(), "checks": checks, "docker_runtime": "not run; engine unavailable", "live_ollama": "not run; adapter validated with mocks"}, indent=2) + "\n", encoding="utf-8")
    if any(item["exit_code"] != 0 for item in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
