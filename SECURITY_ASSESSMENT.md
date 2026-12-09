# Security Assessment — Secure LLM Engineering Lab

**Author:** Jay V. Patel  
**Assessment date:** December 3, 2026  
**Scope:** New `secure_app/` companion, synthetic corpus, tests, local runtime configuration  
**Status:** Local defensive validation completed; live model and container validation outstanding

## Executive assessment

LLMGoat demonstrates intentionally unsafe application patterns. This project translates selected patterns into a separate secure application with enforceable permission, data, rendering, and resource boundaries. The most consequential design change is that model output cannot authorize access or execute operations.

The companion demonstrates practical secure AI engineering through a working interface and 51 passing automated tests. Tests confirm that rejected operations do not reach the model or mutate records, restricted context is excluded, model output is bounded, and response rendering uses text. A runtime dependency audit reported no known vulnerabilities at the assessment date.

This is an educational engineering demonstration. It is not a penetration-test certification, a production deployment, or evidence that all prompt injection and misinformation risks have been eliminated.

## Method and evidence

1. Reviewed the local Flask router, ten challenge modules, frontend rendering, model requests, Docker configuration, and dependency list.
2. Preserved the original lab and existing published portfolio material.
3. Built a separate companion with synthetic fixtures and explicit server-side controls.
4. Ran unit and integration tests against temporary local resources and mocked model responses.
5. Ran the actual application with Waitress on `127.0.0.1:8001`; inspected browser behavior and captured screenshots.
6. Audited locked runtime dependencies using pip-audit. Only dependency names and versions were sent to its advisory service.

No exploit payloads, jailbreak prompts, offensive walkthroughs, production data, or external system testing were introduced in this work.

| Verification | Result | Evidence |
|---|---|---|
| Automated defensive controls | 51 passed | `evidence/secure/test-results/pytest.txt`, `pytest.xml` |
| Runtime dependency audit | 13 packages; no known vulnerabilities reported | `dependency-audit.json` |
| Installed dependency consistency | Passed | `environment-checks.json` |
| Python compilation | Passed | `environment-checks.json` |
| Compose configuration syntax | Passed | `environment-checks.json` |
| Browser validation | Local fixture-mode interactions observed | `tests/browser/validation.json`, screenshots |
| Live Ollama inference | Not run | Adapter contract tests use mocked responses |
| Docker build and execution | Not run | Docker engine unavailable |
| GitHub Actions | Workflow supplied; not run remotely | `.github/workflows/security-checks.yml` |

## Risk decisions and resulting behavior

Priority labels describe remediation order and potential application impact. They are not measured CVSS scores or claims of compromise.

### High priority: model output and application authority

**Risk identified:** The original database endpoint accepts SQL directly, and its frontend interprets model responses as database actions. Server routes do not establish an authenticated authorization boundary.

**Secure fix:** The new model has no tools. A separate operation updates only the status of one synthetic record, accepts only two server-defined values, uses SQL parameters, requires an administrator session, and requires a boolean confirmation. Ordinary viewers receive an authorization error before any write occurs.

**Validation:** Automated tests verify viewer denial with unchanged database state, administrator success, required confirmation, rejected extra fields, and absence of the original action endpoints. Browser evidence records denied and confirmed operations.

**Remaining limitations:** Two shared demo roles are unsuitable for production. A production design needs individual identities, durable auditing, object-level permissions, and appropriate reauthentication for consequential actions. A confirmation checkbox is not a separate approval workflow.

### High priority: unsafe output rendering

**Risk identified:** Original frontend components insert model output into HTML rendering sinks.

**Secure fix:** The companion buffers the complete answer, checks it, and assigns it using `textContent`. It does not support generated HTML. A CSP disallows inline scripts and framing, and static assets are local.

**Validation:** Tests inspect the response contract and frontend sink; browser validation displays a benign `<strong>` formatting fixture literally and confirms there is no corresponding child element in the response container.

**Remaining limitations:** Restoring rich content rendering would require a new sanitization and rendering review. CSP complements safe sinks; it does not replace them.

### High priority: sensitive context and retrieval integrity

**Risk identified:** Original modules combine a public chatbot with confidential-looking lab reference content; retrieval relevance does not establish access rights. Original store-management routes accept changes without role checks.

**Secure fix:** Use only newly authored synthetic data. Verify every approved file against a version-controlled SHA-256 manifest at startup. Apply classification filtering before relevance selection. Exclude all restricted content from model context even for administrators. Do not provide upload, ingestion, or store-reset endpoints.

**Validation:** Tests verify viewer filtering, administrator context exclusion, changed-file rejection, manifest path containment, and absent ingestion routes. Output tests withhold a known synthetic canary and redact email-shaped text.

**Remaining limitations:** The manifest and code share a trust boundary; a trusted maintainer can change both. Canary matching and email redaction are limited controls, not comprehensive DLP. The retriever is topic-based and does not exercise a production vector database or model training pipeline.

### Medium priority: malformed requests, abuse, and provider failure

**Risk identified:** Original input validation is minimal, most generation calls lack explicit timeouts, and the original streaming route puts prompts in query strings. The reviewed LLM10 module has a 120-second timeout; it is not accurately described as having no timeout.

**Secure fix:** Require authenticated POST requests, exact JSON fields, supported topics, text types and limits, 8 KiB bodies, CSRF validation, same-origin checks, 12 API requests per minute per local address, 60 globally, and two inference slots. The adapter fixes the destination to loopback, disables inherited proxies and redirects, caps generation at 256 tokens, caps context at 2,048 tokens, and caps response and wire sizes.

**Validation:** Tests cover rejected inputs before inference, rate-limit expiry and global enforcement, busy capacity, incomplete responses, redirects, provider errors, output/wire budgets, and the generation deadline. The UI displays a real rate-limit response without resource-exhaustion testing.

**Remaining limitations:** The 20-second generation deadline is checked between reads. A read can extend it by up to the configured three-second read timeout, plus connection/setup scheduling. Token interpretation depends on the provider. Limits are process-local and shared by the local address; distributed deployment requires a shared limiter and identity-aware quotas.

### Medium priority: credentials, errors, and deployment defaults

**Risk identified:** Original Flask startup enables debugging on all interfaces, module exceptions can reach responses, dependencies are unpinned, and the container uses the default root user.

**Secure fix:** Fail startup on missing or weak configuration, hash passwords, generate temporary launcher credentials, use expiring signed sessions with HttpOnly/SameSite cookies, disable debugging, bind native execution to loopback, return generic errors with request identifiers, and log only operation/status identifiers. Supply exact dependency versions and container hardening settings.

**Validation:** Tests cover missing secrets, bad credentials, token rotation, logout, cookies, headers, remote-address rejection, and absent confidential markers in response/log output. Runtime dependencies were audited. Compose syntax was validated.

**Remaining limitations:** Local HTTP requires `SESSION_COOKIE_SECURE=False`; this configuration must not be exposed publicly. Cookies are signed, not encrypted, and contain only role/session metadata. Immediate server-side revocation of a copied cookie is not implemented; expiry/restart or key rotation invalidates it. Dependencies are version-pinned without artifact hashes; the base image uses a mutable tag. Container execution and image scanning remain unverified.

## OWASP coverage and residual AI risk

The [README coverage table](README.md#owasp-llm-top-10-coverage) maps the controls to all ten [OWASP 2025 categories](https://genai.owasp.org/llm-top-10/). Coverage means relevant mitigations are demonstrated, not that every category is solved.

The model can still produce incorrect or irrelevant text. Prompt separation and grounding are defense in depth; authorization, context exclusion, safe rendering, and operation isolation provide the actual application boundaries. Source IDs identify the documents supplied to the model and do not verify generated citations or every claim.

## Portfolio contribution

The new work demonstrates threat modeling, Flask security boundaries, classified retrieval, constrained database operations, defensive provider integration, reproducible tests, dependency review, and clear communication of verification limits. The original lab remains an attributed educational reference. Earlier assessment files are preserved history and are not part of the new runtime.

## Release readiness

Ready for local educational review in fixture mode. Before any broader deployment: validate the intended deployment and container, add enterprise authentication and server-side session management, enforce TLS, configure shared quotas, verify model provenance, lock artifact hashes and image digests, add claim-level answer evaluation, and review operational telemetry retention.

No external deployment or GitHub publication is asserted by this report. Evidence metadata identifies the reviewed source snapshot separately from the original portfolio baseline.
