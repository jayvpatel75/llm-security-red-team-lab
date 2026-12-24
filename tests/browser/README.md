# Browser validation record

`validation.json` records observed interactions with the running local fixture-mode application using a connected browser. It is a manual/agent-driven validation record, not an unattended browser regression suite.

Replay instructions and expected filenames are in `docs/evidence-guide.md`. The automated regression suite lives under `tests/unit/` and `tests/integration/` and runs with `python -m pytest -q`.

Images illustrate visible state. Integration tests separately establish that rejected requests do not call the model or modify records. No browser evidence claims a live-model run.
