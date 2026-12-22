from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import settings

# Argon2id is the default in argon2-cffi (RFC 9106 balanced parameters)
_ph = PasswordHasher()


def _derive_subkey(purpose: str) -> bytes:
    """Derive a domain-separated 32-byte key from JWT_SECRET_KEY."""
    return hmac.new(
        settings.JWT_SECRET_KEY.encode("utf-8"),
        f"rechargeme:{purpose}".encode("utf-8"),
        hashlib.sha256,
    ).digest()


# ---- Passwords ----

def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return _ph.verify(hashed_password, plain_password)
    except (VerifyMismatchError, InvalidHashError, ValueError):
        return False


def password_needs_rehash(hashed_password: str) -> bool:
    try:
        return _ph.check_needs_rehash(hashed_password)
    except InvalidHashError:
        return True


# ---- JWT Access Tokens ----

def create_access_token(
    user_id: str,
    email: str,
    extra_claims: Optional[Dict[str, Any]] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload: Dict[str, Any] = {
        "sub": user_id,
        "email": email,
        "type": "access",
        "jti": secrets.token_hex(16),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={"require": ["sub", "exp", "type"]},
    )
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    return payload


# ---- Opaque Refresh & Reset Tokens ----

def generate_opaque_token(nbytes: int = 48) -> str:
    return secrets.token_urlsafe(nbytes)


def hash_opaque_token(token: str, purpose: str = "refresh") -> str:
    key = _derive_subkey(f"token:{purpose}")
    return hmac.new(key, token.encode("utf-8"), hashlib.sha256).hexdigest()


# ---- Handover / Return 4-digit PINs ----

def generate_handover_pin() -> str:
    return f"{secrets.randbelow(10000):04d}"


def hash_pin(pin: str, context_id: str) -> str:
    key = _derive_subkey("pin-hash")
    msg = f"{context_id}:{pin}".encode("utf-8")
    return hmac.new(key, msg, hashlib.sha256).hexdigest()


def verify_pin(pin: str, expected_hash: str, context_id: str) -> bool:
    if not expected_hash or not pin:
        return False
    candidate = hash_pin(pin.strip(), context_id)
    return hmac.compare_digest(candidate, expected_hash)


def encrypt_pin(pin: str, context_id: str) -> str:
    """Encrypt a short 4-digit PIN using domain-separated HMAC-SHA256 CTR + tag.

    Avoids storing plaintext PINs in MongoDB while allowing the authorized
    borrower to re-read their active PIN across reloads.
    """
    enc_key = _derive_subkey("pin-enc")
    mac_key = _derive_subkey("pin-mac")
    nonce = secrets.token_bytes(16)
    stream = hmac.new(enc_key, nonce + context_id.encode("utf-8"), hashlib.sha256).digest()
    pt = pin.encode("utf-8")
    ct = bytes(b ^ s for b, s in zip(pt, stream))
    tag = hmac.new(mac_key, nonce + context_id.encode("utf-8") + ct, hashlib.sha256).digest()[:16]
    return base64.urlsafe_b64encode(nonce + ct + tag).decode("ascii")


def decrypt_pin(token: Optional[str], context_id: str) -> Optional[str]:
    if not token:
        return None
    try:
        raw = base64.urlsafe_b64decode(token.encode("ascii"))
        if len(raw) < 33:
            return None
        nonce, ct, tag = raw[:16], raw[16:-16], raw[-16:]
        mac_key = _derive_subkey("pin-mac")
        expected_tag = hmac.new(
            mac_key, nonce + context_id.encode("utf-8") + ct, hashlib.sha256
        ).digest()[:16]
        if not hmac.compare_digest(tag, expected_tag):
            return None
        enc_key = _derive_subkey("pin-enc")
        stream = hmac.new(enc_key, nonce + context_id.encode("utf-8"), hashlib.sha256).digest()
        pt = bytes(b ^ s for b, s in zip(ct, stream))
        return pt.decode("utf-8")
    except Exception:
        return None
