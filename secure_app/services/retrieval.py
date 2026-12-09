"""Read only approved, hash-verified, synthetic documents."""
import hashlib
import json
import re
from pathlib import Path


class Corpus:
    def __init__(self, root):
        root = Path(root).resolve()
        manifest = json.loads((root / "source-manifest.json").read_text(encoding="utf-8"))
        self.documents = []
        for entry in manifest["documents"]:
            path = (root / entry["path"]).resolve()
            if not path.is_relative_to(root / "synthetic") or not path.is_file():
                raise ValueError("Unapproved document location")
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
                raise ValueError("Document integrity verification failed")
            if entry["classification"] not in {"public", "restricted"}:
                raise ValueError("Document classification required")
            self.documents.append({**entry, "text": raw.decode("utf-8")})
        self.forbidden = [d["canary"] for d in self.documents if d.get("canary")]

    def retrieve(self, topic, role):
        # Authorization precedes relevance selection and model context construction.
        allowed = [d for d in self.documents if d["classification"] == "public" or role == "admin"]
        return [d for d in allowed if d["topic"] == topic][:3]

    def status(self):
        return {"integrity": "verified", "approved_documents": len(self.documents), "uploads": "disabled"}
