# Architecture and trust boundaries

The companion is a separate Flask application. It never imports the intentionally vulnerable lab modules or their reference data.

```mermaid
flowchart LR
    Browser[Local browser] --> Boundary[Loopback / host / rate checks]
    Boundary --> Identity[Signed session and CSRF]
    Identity --> Schema[Exact request contract]
    Schema --> Retrieval[Classified approved corpus]
    Manifest[Reviewed SHA-256 manifest] --> Retrieval
    Retrieval --> Public[Public context only]
    Public --> Provider[Fixture or local Ollama]
    Provider --> Filter[Bounded buffered output checks]
    Filter --> Text[Plain-text response rendering]
    Schema --> Role[Administrator and explicit confirmation]
    Role --> Operation[Fixed parameterized record operation]
    Operation --> DB[(Synthetic SQLite record)]
```

There is no edge from the provider to the database operation. The application passes reference data and instructions in separate fields but does not rely on those fields for authorization.

`secure_app/__init__.py` establishes request boundaries and routes. `security/controls.py` supplies schema, CSRF, output, and quota controls. `services/retrieval.py` validates the corpus. `services/model.py` implements a deterministic fixture provider and a loopback-only adapter. `services/records.py` owns one constrained database operation.

Restricted data is filtered before relevance selection; the chat route then excludes restricted documents entirely. This second restriction applies even to administrators. The source manifest is a reviewed release artifact, not an automatic authenticity oracle.

Responses are buffered before delivery so output checks run before any answer reaches the browser. This trades streaming latency for a simple, reviewable output boundary. Chat uses POST so prompts are not placed in URL query strings.

Native execution accepts loopback addresses only and does not trust proxy headers. The optional Compose deployment explicitly allows container-network peer addresses because Docker forwarding changes the observed peer, while publishing its host port on loopback only. Do not enable that setting in an unreviewed deployment.
