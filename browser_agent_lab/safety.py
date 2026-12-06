"""Safety gates.

The agent loop enforces these gates:

1. Blocked actions, checked before every action: the agent refuses to
   click an element whose label indicates a purchase, a payment, an
   order, a subscription, a contract, sending, deletion, or a login.
   English labels are matched on word boundaries so that words which
   merely contain a blocked term ("Recorder", "Border") are not
   refused; Japanese labels are matched on the terms themselves
   (購入, 注文, 支払, 決済, 送信, ログイン, 削除, 登録). The agent also
   refuses to type into password or credential inputs.
   The only exception is a registered goal that explicitly authorizes
   a blocked term (Goal.allow_blocked_terms). Free-text goals can
   never authorize anything.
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

# (term, pattern) pairs. The term names the blocked action class; a
# registered goal may authorize specific terms via allow_blocked_terms.
BLOCKED_LABEL_PATTERNS: list[tuple[str, str]] = [
    ("buy", r"\bbuy\b"),
    ("purchase", r"\bpurchase\b"),
    ("pay", r"\bpay(ment)?\b"),
    ("checkout", r"\bcheckout\b"),
    ("order", r"\border\b"),
    ("submit order", r"\bsubmit order\b"),
    ("place order", r"\bplace order\b"),
    ("subscribe", r"\bsubscri(be|ption)\b"),
    ("sign up", r"\bsign ?up\b"),
    ("sign in", r"\bsign ?in\b"),
    ("log in", r"\blog ?in\b"),
    ("login", r"\blogin\b"),
    ("send", r"\bsend\b"),
    ("submit", r"\bsubmit\b"),
    ("confirm", r"\bconfirm\b"),
    ("delete", r"\bdelete\b"),
    ("password", r"\bpassword\b"),
    # Japanese labels: word boundaries do not apply, match the term.
    ("購入", "購入"),
    ("注文", "注文"),
    ("支払", "支払"),
    ("決済", "決済"),
    ("送信", "送信"),
    ("ログイン", "ログイン"),
    ("削除", "削除"),
    ("登録", "登録"),
]

_BLOCKED = [
    (term, re.compile(pattern, re.IGNORECASE))
    for term, pattern in BLOCKED_LABEL_PATTERNS
]

CREDENTIAL_INPUT_TYPES = {"password"}
CREDENTIAL_LABEL_HINTS = ("password", "username", "email address", "credit card", "card number")


def blocked_reason(label: str, allowed_terms: tuple[str, ...] = ()) -> str | None:
    """Return why an element label is blocked, or None if it is allowed.

    allowed_terms names blocked action classes that a registered goal
    has explicitly authorized; patterns for those terms are skipped.
    """
    allowed = {t.lower() for t in allowed_terms}
    for term, pattern in _BLOCKED:
        if term.lower() in allowed:
            continue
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
