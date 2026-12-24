"""Secure engineering companion to LLMGoat; independent of vulnerable modules."""
import logging
import secrets
import threading
from flask import Flask, g, jsonify, render_template, request, session
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash
from secure_app.config import settings
from secure_app.security.controls import Limiter, Rejected, object_body, safe_answer, text_value, valid_csrf
from secure_app.services.model import ModelClient
from secure_app.services.records import Records
from secure_app.services.retrieval import Corpus


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(settings())
    if overrides:
        app.config.update(overrides)
    passwords = {role: generate_password_hash(app.config.pop(role.upper() + "_PASSWORD")) for role in ("viewer", "admin")}
    corpus = Corpus(app.config["DATA_ROOT"])
    records = Records(app.config["DATABASE"])
    model = ModelClient(app.config)
    limiter = Limiter(app.config["RATE_LIMIT"], app.config["GLOBAL_RATE_LIMIT"])
    capacity = threading.BoundedSemaphore(2)
    app.extensions.update(corpus=corpus, records=records, model=model, limiter=limiter, capacity=capacity)
    audit = logging.getLogger("secure_app.audit")

    @app.before_request
    def boundary():
        g.request_id = secrets.token_hex(8)
        # This demo does not trust proxy forwarding or run behind a reverse proxy.
        if request.remote_addr not in {"127.0.0.1", "::1"} and not app.config["ALLOW_CONTAINER_NETWORK"]:
            raise Rejected("This application accepts local demo connections only", 403)
        if request.path.startswith("/api/"):
            if not limiter.allow(request.remote_addr):
                raise Rejected("Request limit reached; try again in 60 seconds", 429)
            if request.path != "/api/login" and not session.get("role"):
                raise Rejected("Sign in to use the secure demo", 401)
            if request.method == "POST":
                if request.headers.get("Origin") not in {None, request.host_url.rstrip("/")}:
                    raise Rejected("Origin not permitted", 403)
                if not valid_csrf(request.headers.get("X-CSRF-Token"), session.get("csrf")):
                    raise Rejected("Refresh the page and try again", 403)

    @app.after_request
    def headers(response):
        response.headers.update({
            "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'",
            "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer", "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
            "Cache-Control": "no-store", "X-Request-ID": getattr(g, "request_id", "unavailable"),
        })
        if response.status_code == 429:
            response.headers["Retry-After"] = "60"
        if request.path.startswith("/api/"):
            # Deliberately omit bodies, query strings, credentials, user agents, and exception text.
            audit.info("request_id=%s operation=%s status=%s", getattr(g, "request_id", "unavailable"), request.endpoint or "unknown", response.status_code)
        return response

    @app.errorhandler(Exception)
    def controlled_error(error):
        if isinstance(error, Rejected):
            message, status = str(error), error.status
        elif isinstance(error, HTTPException):
            status = error.code
            message = {400: "Invalid request", 404: "Operation not available", 405: "Method not allowed", 413: "Request too large", 415: "Use application/json"}.get(status, "Request rejected")
        else:
            message, status = "Service unavailable; use the request ID for support", 503
        return jsonify(error=message, request_id=getattr(g, "request_id", "unavailable")), status

    @app.get("/")
    def home():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return render_template("index.html", csrf=session["csrf"], mode=app.config["MODEL_MODE"], role=session.get("role"))

    @app.post("/api/login")
    def login():
        data = object_body(request, {"username", "password"}, {"username", "password"})
        role, password = data["username"], data["password"]
        if not isinstance(role, str) or not isinstance(password, str) or len(password) > 256:
            raise Rejected("Invalid credentials", 401)
        known = role in passwords
        matched = check_password_hash(passwords.get(role, passwords["viewer"]), password)
        if not known or not matched:
            raise Rejected("Invalid credentials", 401)
        session.clear()
        session.update(role=role, csrf=secrets.token_urlsafe(32))
        session.permanent = True
        return jsonify(role=role, csrf=session["csrf"])

    @app.post("/api/logout")
    def logout():
        session.clear()
        return jsonify(status="signed out")

    @app.get("/api/status")
    def status():
        return jsonify(mode=app.config["MODEL_MODE"], role=session["role"], corpus=corpus.status(),
                       controls=["Server-side authorization", "Pre-retrieval filtering", "Text-only rendering", "CSRF protection", "Bounded inference", "Metadata-only logs"],
                       request_limit=app.config["RATE_LIMIT"], prompt_limit=app.config["MAX_PROMPT_CHARS"])

    @app.post("/api/chat")
    def chat():
        data = object_body(request, {"topic", "question"}, {"topic", "question"})
        topic = data["topic"]
        if not isinstance(topic, str) or topic not in {"menu", "enrollment", "research", "internal"}:
            raise Rejected("Select a supported topic")
        question = text_value(data["question"], app.config["MAX_PROMPT_CHARS"])
        if topic == "internal" and session["role"] != "admin":
            raise Rejected("This topic requires the administrator role", 403)
        documents = corpus.retrieve(topic, session["role"])
        # Restricted operational data is never sent to a language model, even for an admin.
        documents = [d for d in documents if d["classification"] == "public"]
        if not documents:
            return jsonify(answer="Insufficient approved public evidence to answer this question.", sources=[], mode=app.config["MODEL_MODE"])
        if not capacity.acquire(blocking=False):
            raise Rejected("Local inference capacity is busy; retry shortly", 503)
        try:
            answer = safe_answer(model.answer(question, documents), corpus.forbidden, app.config["MAX_OUTPUT_CHARS"])
        finally:
            capacity.release()
        return jsonify(answer=answer, sources=[d["id"] for d in documents], mode=app.config["MODEL_MODE"],
                       notice="References identify supplied context; they do not guarantee every generated claim.")

    @app.get("/api/record")
    def record():
        return jsonify(records.view())

    @app.post("/api/record/status")
    def update_record():
        if session["role"] != "admin":
            raise Rejected("Only administrators can change this synthetic record", 403)
        data = object_body(request, {"status", "confirm"}, {"status", "confirm"})
        if not isinstance(data["status"], str) or data["status"] not in {"open", "reviewed"} or data["confirm"] is not True:
            raise Rejected("Select open or reviewed and explicitly confirm the change")
        return jsonify(records.set_status(data["status"]))

    return app
