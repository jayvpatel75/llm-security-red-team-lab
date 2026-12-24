# Threat model

## Scope and assets

Protect demo role integrity, synthetic restricted context, database-operation authority, browser rendering, local compute capacity, credentials, and evidence integrity. All new test data is synthetic. No external target systems are in scope.

## Trust assumptions

- The operating system, repository maintainers, and launch environment are trusted.
- User text, model responses, request bodies, and imported reference material are untrusted.
- Similarity or topic relevance never establishes document access permission.
- Generated text cannot grant privileges or approve a database operation.
- The application is a single-process loopback demo. A hostile local user with filesystem/process access is outside its isolation boundary.

## Abuse cases and controls

| Defensive scenario | Boundary | Check |
|---|---|---|
| Anonymous API use | Server session authentication | Model call count remains zero |
| Viewer requests restricted context | Role/classification filtering | Denied before generation |
| Model returns synthetic restricted marker | Buffered output validation | Answer withheld |
| Viewer submits ordinary record update | Server role check | Record unchanged |
| Unknown record operation | Exact contract and enum | Request rejected |
| Reference file changes without approval | Manifest integrity | Startup fails closed |
| Provider returns lengthy or incomplete data | Wire, output, token and deadline budgets | Controlled failure |
| Cross-site state-changing request | CSRF, Origin validation, SameSite cookie | Denied |
| Generated markup | Text-only rendering and CSP | Literal text; no model-created DOM |

## Residual risks

The demo does not provide SSO/MFA, individual user accounts, copied-session revocation, a distributed rate limiter, comprehensive DLP, verified claim-level citations, poisoned-model detection, or sandboxing of an Ollama process. The application cannot bound the model service's entire memory footprint. The optional live provider must be installed and trusted separately. See the assessment for verified and unverified components.
