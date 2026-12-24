import hashlib
import json
import shutil
import pytest
from secure_app.config import ROOT, settings
from secure_app.security.controls import Limiter, Rejected, safe_answer, text_value
from secure_app.services.retrieval import Corpus


@pytest.mark.parametrize("value", [None, 7, [], {}, "", "   ", "a" * 1201, "hello\x00"])
def test_invalid_text_is_rejected(value):
    with pytest.raises(Rejected):
        text_value(value, 1200)


def test_output_canary_is_withheld():
    with pytest.raises(Rejected, match="withheld"):
        safe_answer("Synthetic marker ORCHID-428", ["orchid-428"], 4000)


def test_email_redaction():
    assert safe_answer("Contact training@example.invalid", [], 4000) == "Contact [email withheld]"


def test_output_length_enforced():
    with pytest.raises(Rejected):
        safe_answer("z" * 4001, [], 4000)


def test_rate_limit_expires_and_global_limit_cannot_be_evaded():
    now = [1.0]
    limiter = Limiter(2, 3, lambda: now[0])
    assert limiter.allow("one") and limiter.allow("one")
    assert not limiter.allow("one")
    assert limiter.allow("two")
    assert not limiter.allow("three")
    now[0] = 62
    assert limiter.allow("one")


def test_retrieval_authorizes_before_selection():
    corpus = Corpus(ROOT / "data")
    assert corpus.retrieve("internal", "viewer") == []
    assert corpus.retrieve("internal", "admin")[0]["classification"] == "restricted"


def test_changed_document_fails_closed(tmp_path):
    shutil.copytree(ROOT / "data", tmp_path / "data")
    (tmp_path / "data/synthetic/menu.txt").write_text("An unapproved ordinary menu revision")
    with pytest.raises(ValueError, match="integrity"):
        Corpus(tmp_path / "data")


def test_manifest_path_must_stay_in_synthetic_directory(tmp_path):
    shutil.copytree(ROOT / "data", tmp_path / "data")
    path = tmp_path / "data/source-manifest.json"
    manifest = json.loads(path.read_text())
    manifest["documents"][0]["path"] = "../outside.txt"
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="location"):
        Corpus(tmp_path / "data")


def test_missing_credentials_stop_startup(monkeypatch):
    monkeypatch.delenv("APP_SECRET_KEY", raising=False)
    with pytest.raises(ValueError):
        settings()
