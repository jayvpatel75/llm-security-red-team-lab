# Secure LLM Engineering Lab

**A defensive AI application portfolio by Jay V. Patel, inspired by LLMGoat.**

This project demonstrates how to replace intentionally unsafe LLM application patterns with server-enforced security boundaries. It includes a runnable Flask application, synthetic reference data, safe automated tests, a remediation register, and an evidence-backed security assessment.

![Secure application overview](evidence/secure/screenshots/01-secure-overview.jpg)

## Start here

| For | Recommended starting point |
|---|---|
| Hiring managers | [Security assessment](SECURITY_ASSESSMENT.md): results, engineering decisions, limitations |
| Engineers | [Architecture](docs/architecture.md), [threat model](docs/threat-model.md), and `secure_app/` |
| Reviewers | [Remediation register](docs/remediation-register.md), `tests/`, and [evidence guide](docs/evidence-guide.md) |

## Security enhancements

- Authentication with server-defined viewer and administrator roles; password hashes remain server-side.
- Authorization before retrieval and record modification. Restricted documents never reach the model, including for administrators.
- No model-accessible tools and no arbitrary SQL interface. One explicitly confirmed, parameterized synthetic-record operation.
- Plain-text response rendering, restrictive security headers, CSRF validation, and same-origin requests.
- Strict JSON contracts, bounded request sizes, rate and concurrency limits, and bounded local-model responses.
- Approved synthetic corpus with SHA-256 integrity verification; ingestion and uploads are disabled.
- Credentials generated per launch or supplied through environment variables; errors and application logs omit request content.
- Locked runtime dependencies, a dependency audit, and a pinned-action CI workflow.

**Validation:** 51 automated tests passed locally on Windows / Python 3.14.7. Runtime dependency audit: no known vulnerabilities reported on December 3, 2026. Browser checks exercised the real local application. Docker execution, GitHub Actions execution, and live Ollama inference are not claimed as verified. See the assessment and evidence manifest for exact scope.

## Run locally

Python 3.14 is the validated interpreter. No model download or API key is required for fixture mode.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.lock
.\.venv\Scripts\python.exe scripts\run_demo.py
```

Open **http://127.0.0.1:8001**. The launcher prints temporary passwords for `viewer` and `admin`. Keep them out of screenshots and shared logs. Passwords and the signing key change on restart unless supplied through the environment. Local synthetic record state persists under ignored `.local/`.

On macOS/Linux, use `.venv/bin/python` in place of the Windows interpreter path.

Fixture mode returns approved reference text deterministically. It validates application security controls; it does not measure model resistance to prompt injection. The optional Ollama adapter is documented in [setup](docs/setup.md).

## Run safe checks

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip_audit -r requirements.lock --no-deps --disable-pip
```

The automated tests use ordinary text, synthetic markers, controlled request counts, temporary databases, and mocked providers. They do not contact external target systems. The dependency audit sends package names and versions to a public advisory service.

## OWASP LLM Top 10 coverage

Mappings use the [2025 OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/).

| Category | Implemented boundary | Scope limit |
|---|---|---|
| LLM01 Prompt Injection | Separate trusted policy from reference data; no tools; independently enforce permissions | No claim that prompts or classifiers prevent all instruction manipulation |
| LLM02 Sensitive Information Disclosure | Synthetic-only data, restricted-context exclusion, output canary checks, email redaction | Output checks are not comprehensive DLP |
| LLM03 Supply Chain | Exact dependency versions, advisory audit, pinned workflow actions, source manifest | No artifact-hash dependency lock or model attestation |
| LLM04 Data and Model Poisoning | Approved corpus and fail-closed integrity verification | No training-data or model-weight audit |
| LLM05 Improper Output Handling | Plain-text DOM rendering and restrictive CSP | Rich HTML generation intentionally unsupported |
| LLM06 Excessive Agency | No model tools; narrow, authorized, confirmed record operation | Demo roles are not enterprise identity management |
| LLM07 System Prompt Leakage | No credentials or restricted operational data in prompts | Prompt confidentiality is not guaranteed |
| LLM08 Vector and Embedding Weaknesses | Classification before retrieval, immutable approved corpus | Retrieval is topic-filtered, not a production vector database |
| LLM09 Misinformation | Context source IDs; no generation without approved evidence | Source IDs do not prove claim-level accuracy |
| LLM10 Unbounded Consumption | Request, output, wire-byte, token, rate, concurrency, and timeout limits | In-process limits suit a single-process local demo |

## Repository layout

`secure_app/` contains the new application. `data/synthetic/` contains newly authored fixtures. `tests/unit/` and `tests/integration/` hold defensive checks; `tests/browser/` records browser validation. `evidence/secure/` contains only new defensive evidence. `docs/` explains architecture, controls, setup, and provenance.

The earlier `docs/labs/`, `evidence/llm01/`, `evidence/llm02/`, and CSV results are preserved historical portfolio material. They are not imported, served, or executed by the secure application. Historical observations are not represented as new validation.

## Attribution and scope

The original intentionally vulnerable educational project is [INE Labs / LLMGoat](https://github.com/ine-labs/LLMGoat). Its original MIT notice credits **Litesh Ghute** and is retained in [LICENSE](LICENSE). See [upstream provenance](docs/upstream-provenance.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

This is a separate secure engineering companion with a deliberately reduced feature set, not an assertion that every original LLMGoat challenge has been patched. All new verification is defensive and confined to synthetic local resources. See [SECURITY.md](SECURITY.md) for scope and deployment boundaries.
