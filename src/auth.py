"""Small, testable authentication helpers for the classroom demo."""

from __future__ import annotations

import hashlib
import hmac

from src.config import DEMO_PASSWORD_SHA256, DEMO_USERNAME


def hash_password(password: str) -> str:
    """Return a stable SHA-256 digest for a supplied password."""

    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def authenticate(username: str, password: str) -> bool:
    """Validate the predefined demo account using constant-time comparisons."""

    normalized_username = username.strip().lower()
    username_ok = hmac.compare_digest(normalized_username, DEMO_USERNAME)
    password_ok = hmac.compare_digest(hash_password(password), DEMO_PASSWORD_SHA256)
    return username_ok and password_ok


def masked_username(username: str) -> str:
    """Return a compact display name that avoids echoing unexpected long input."""

    clean = username.strip()
    return clean[:24] if clean else "탐정"

