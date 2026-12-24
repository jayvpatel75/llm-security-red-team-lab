# Defensive evidence guide

All new evidence belongs under `evidence/secure/`. Browser captures are actual JPEG screenshots, so filenames use `.jpg`. This supersedes the initial proposed PNG names. Do not convert a rendered illustration into a claimed application screenshot.

## Capture checklist

| Screen | Safe action | Expected result | Filename |
|---|---|---|---|
| Landing page | Open loopback demo before login | Educational scope and fixture-mode badge | `01-secure-overview.jpg` |
| Viewer chat | Ask an ordinary menu question | Synthetic answer and approved source ID | `02-supported-response.jpg` |
| Input validation | Submit more than 1,200 characters of ordinary text | 400 validation error | `03-input-validation.jpg` |
| Output rendering | Ask menu question containing the approved benign formatting fixture | Literal `<strong>` text, no corresponding response child element | `04-safe-output-rendering.jpg` |
| Record operation | Viewer confirms a synthetic status change | 403 and unchanged record | `05-authorization-denied.jpg` |
| Retrieval boundary | Viewer selects restricted operations topic | 403 before model inference | `06-retrieval-isolation.jpg` |
| Abuse protection | Use enough small ordinary UI requests to reach the configured local quota | 429 response and retry guidance; stop at the limit | `07-rate-limit.jpg` |
| Record operation | Administrator confirms a permitted synthetic update | Updated record and success message | `08-confirmed-admin-update.jpg` |
| Evidence preview | Open rendered actual pytest output and environment checks | Recorded test summary and source artifact names | `09-defensive-test-results.jpg` |
| Header evidence | Open preview of headers obtained from actual local HTTP response | CSP, nosniff, frame denial, no-store; no cookie value | `10-security-headers.jpg` |
| Documentation preview | Render the repository README | Project purpose, attribution, setup, validation limits | `11-readme.jpg` |
| Documentation preview | Render the assessment | Executive assessment, results, risks and limitations | `12-security-assessment.jpg` |
| Missing evidence | Choose research references and ask an ordinary source question | Insufficient-evidence answer and no generation | `13-insufficient-evidence.jpg` |

## What images establish

UI screenshots establish visible behavior only. A 403 screenshot does not by itself establish a zero model-call count; the integration tests provide that assertion. Header and test screenshots are explicitly labeled previews of recorded artifacts, not screenshots of browser developer tools or a terminal.

The actual provider-error path, canary suppression, timeouts, and wire budgets are verified in automated tests. No live-provider failure screenshot is claimed. If you later capture one, stop your own local provider and submit a benign question in live mode; show the generic error and request ID in `14-live-provider-unavailable.jpg`, never internal exception details or credentials.

## Reproduce previews

Run `python scripts/preview_evidence.py` from the repository virtual environment after tests. It renders existing Markdown and test artifacts under ignored `.local/evidence-preview/`, then serves them only on `127.0.0.1:8002`. The preview is separate from the secure runtime. Stop it with Ctrl+C.

## Evidence integrity

`evidence/secure/manifest.json` records acquisition method, mode, source baseline, source-file hashes, artifact hashes, capture timestamps, and verification limits. Screenshot hashes show whether files changed after capture; they do not prove absence of tampering before capture. A source snapshot hash links evidence to reviewed source files without creating a self-referential Git commit hash.

Never capture temporary passwords, cookies, populated environment files, real personal data, or unrelated desktop windows. Do not label fixture output as a live model result. Existing historical evidence outside `evidence/secure/` is not part of this validation set.
