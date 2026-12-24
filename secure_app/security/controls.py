"""Server-enforced controls independent of generated instructions."""
import hmac
import re
import threading
import time
from collections import defaultdict, deque


class Rejected(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class Limiter:
    """Bounded in-process limiter for the single-process loopback demo."""
    def __init__(self, per_identity, global_limit, clock=time.monotonic):
        self.limit, self.global_limit, self.clock = per_identity, global_limit, clock
        self.lock = threading.Lock()
        self.events = defaultdict(deque)

    def allow(self, identity):
        with self.lock:
            now = self.clock()
            for key in list(self.events):
                while self.events[key] and self.events[key][0] <= now - 60:
                    self.events[key].popleft()
                if not self.events[key]:
                    del self.events[key]
            own, all_events = self.events[identity], self.events["__global__"]
            if len(own) >= self.limit or len(all_events) >= self.global_limit:
                return False
            own.append(now)
            all_events.append(now)
            return True


def object_body(request, allowed, required):
    if not request.is_json:
        raise Rejected("Use application/json", 415)
    data = request.get_json()
    if not isinstance(data, dict) or set(data) - allowed or required - set(data):
        raise Rejected("Request fields do not match the supported operation")
    return data


def text_value(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise Rejected(f"Enter text between 1 and {limit} characters")
    if any(ord(c) < 32 and c not in "\n\t" for c in value):
        raise Rejected("Unsupported control characters")
    return value.strip()


def valid_csrf(supplied, expected):
    return isinstance(supplied, str) and isinstance(expected, str) and hmac.compare_digest(supplied, expected)


def safe_answer(text, forbidden, limit):
    if not isinstance(text, str) or len(text) > limit:
        raise Rejected("The provider response exceeded the safe response contract", 502)
    # Canary matches cover known synthetic restricted content, not universal DLP.
    if any(marker.casefold() in text.casefold() for marker in forbidden):
        raise Rejected("Response withheld by the sensitive-data control", 502)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email withheld]", text)
    return text
