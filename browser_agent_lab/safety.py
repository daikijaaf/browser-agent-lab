"""Safety gates.

The agent loop enforces these gates:

1. Blocked actions, checked before every action: the agent refuses to
   click an element whose label indicates a purchase, a payment, an
   order submission, sending, or a login credential field. It also
   refuses to type into password or credential inputs.
2. Host allowlist, checked before a click: navigation is limited to
   the configured hosts (localhost for the demo). A link whose href
   leaves the allowlist is refused before it is followed.
3. Host allowlist, enforced again during and after navigation: every
   request the page makes is intercepted, and a request to a host
   outside the allowlist is aborted. After each navigation completes,
   the landed URL is checked again; if its host is outside the
   allowlist, the run stops with the stop reason "safety_gate" and the
   landed URL is written to the log.
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

BLOCKED_LABEL_PATTERNS = [
    r"\bbuy\b",
    r"\bpurchase\b",
    r"\bpay(ment)?\b",
    r"\bcheckout\b",
    r"\bsubmit order\b",
    r"\bplace order\b",
    r"\bsend\b",
    r"\blog ?in\b",
    r"\bsign ?in\b",
    r"\bpassword\b",
]

_BLOCKED = [re.compile(p, re.IGNORECASE) for p in BLOCKED_LABEL_PATTERNS]

CREDENTIAL_INPUT_TYPES = {"password"}
CREDENTIAL_LABEL_HINTS = ("password", "username", "email address", "credit card", "card number")


def blocked_reason(label: str) -> str | None:
    """Return why an element label is blocked, or None if it is allowed."""
    for pattern in _BLOCKED:
        if pattern.search(label or ""):
            return f"label matches blocked pattern '{pattern.pattern}'"
    return None


def is_credential_field(element: dict) -> bool:
    if element.get("input_type") in CREDENTIAL_INPUT_TYPES:
        return True
    label = (element.get("label") or "").lower()
    return element.get("tag") == "input" and any(h in label for h in CREDENTIAL_LABEL_HINTS)


def host_allowed(url: str, allowed_hosts: set[str]) -> bool:
    host = urlparse(url).hostname or ""
    return host in allowed_hosts
