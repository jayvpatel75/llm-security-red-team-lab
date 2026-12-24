# Setup and verification

## Native fixture mode — validated path

Use Python 3.14. Create `.venv`, install `requirements-dev.lock`, and run `scripts/run_demo.py` as shown in the README. The script supplies temporary values for otherwise-required credentials and starts Waitress on `127.0.0.1:8001`. Stop with Ctrl+C. Signing keys and passwords are not written to disk by the launcher.

The `.env.example` file documents configuration; the native launcher does **not** automatically read `.env`. Set environment variables in the launching process to override defaults. Never commit actual credentials, `.local/`, cookies, or credential-bearing terminal captures.

`viewer` can use public chat and view the synthetic request. `admin` can explicitly change its status between `open` and `reviewed`. Neither role can make chat invoke operations. Restricted documents are never supplied to a model.

## Optional local Ollama — not live-validated

Use a separately trusted, already installed Ollama service and an already available model. This project never downloads models. Before launching:

```powershell
$env:MODEL_MODE = 'ollama'
$env:OLLAMA_MODEL = 'mistral'
.\.venv\Scripts\python.exe scripts\run_demo.py
```

The destination is fixed to `http://127.0.0.1:11434/api/generate`; arbitrary URLs and proxy environment settings are not used. A model identifier must pass the configuration allowlist. Provider failures return controlled errors. Live answer quality and provider resource isolation remain outside the verified fixture-mode results.

## Optional Docker — syntax checked, runtime not validated

Set `APP_SECRET_KEY` to at least 32 random characters and distinct `VIEWER_PASSWORD` and `ADMIN_PASSWORD` values of at least 16 characters in your process environment. Compose can also read a private `.env` file; keep it ignored. Run `docker compose up --build` when Docker is available.

The image runs as UID 10001. Compose publishes only `127.0.0.1:8001`, drops capabilities, prevents privilege escalation, uses a read-only root filesystem and small temporary mounts, and sets memory/CPU/process limits. Container mode is fixture-only. The native Ollama loopback address does not target the host from inside a container.

The container peer-address exception is explicit through `ALLOW_CONTAINER_NETWORK=1`. Its network isolation relies on the supplied Compose port binding and must be reviewed before deployment changes. The mutable base image tag, image digest locking, image scanning, and runtime behavior still require validation.

## Safe automated verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q --junitxml=evidence/secure/test-results/pytest.xml
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip_audit -r requirements.lock --no-deps --disable-pip --format json --output evidence/secure/test-results/dependency-audit.json
docker compose config --no-interpolate --quiet
```

Tests create temporary databases and do not need the running app, credentials, or a live model. Runtime requirements are fully version-pinned, including transitive dependencies. Development tools are separately pinned. The locks were resolved on Windows; Linux installation is covered by the supplied workflow but has not yet run remotely. Advisories can change after the recorded audit.

For manual evidence, use [the evidence guide](evidence-guide.md). The optional evidence preview script renders existing report and test artifacts for screenshots; it is not part of the application runtime.
