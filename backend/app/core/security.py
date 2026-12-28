"""Security utilities: bcrypt password hashing, JWT auth, RBAC, Fernet encryption,
prompt-injection defense, and sliding-window API rate limiting."""

from __future__ import annotations

import base64
import hashlib
import json
import re
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from typing import Any, Deque, Dict, Iterable, Optional, Tuple

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db

ALGORITHM = "HS256"
ROLE_HIERARCHY = {
    "viewer": 1,
    "analyst": 2,
    "manager": 3,
    "admin": 4,
}

# Patterns commonly used in prompt injection attacks inside untrusted web/document content
PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(previous|system|developer)\s+", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(in\s+)?developer\s+mode", re.IGNORECASE),
    re.compile(r"reveal\s+(your\s+)?(system\s+prompt|api\s+key|secret|credentials)", re.IGNORECASE),
    re.compile(r"exfiltrate|bypass\s+approval|disable\s+emergency\s+stop", re.IGNORECASE),
    re.compile(r"<\s*/?\s*system\s*>", re.IGNORECASE),
    re.compile(r"execute\s+shell|rm\s+-rf|curl\s+http", re.IGNORECASE),
]

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt with a random salt."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception:
        return False


def create_access_token(
    subject: str,
    role: str,
    email: str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a signed JWT access token."""
    settings = get_settings()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload = {
        "sub": str(subject),
        "role": role,
        "email": email,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "access",
    }
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a signed JWT access token."""
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        if payload.get("type") != "access" or not payload.get("sub"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token payload.",
            )
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired.",
        ) from exc
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate authentication credentials.",
        ) from exc


def _get_fernet() -> Fernet:
    """Derive a valid 32-byte Fernet key from APP_ENCRYPTION_KEY."""
    settings = get_settings()
    digest = hashlib.sha256(settings.app_encryption_key.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret_payload(data: Dict[str, Any]) -> str:
    """Encrypt OAuth tokens or API credentials before database storage."""
    raw = json.dumps(data, sort_keys=True).encode("utf-8")
    return _get_fernet().encrypt(raw).decode("utf-8")


def decrypt_secret_payload(token: Optional[str]) -> Dict[str, Any]:
    """Decrypt stored OAuth tokens or API credentials."""
    if not token:
        return {}
    try:
        raw = _get_fernet().decrypt(token.encode("utf-8"))
        return json.loads(raw.decode("utf-8"))
    except (InvalidToken, json.JSONDecodeError):
        return {}


def mask_secret_dict(data: Dict[str, Any]) -> Dict[str, str]:
    """Return a safe, masked representation of stored credentials (never raw secrets)."""
    masked: Dict[str, str] = {}
    for key, val in data.items():
        text = str(val or "")
        if not text:
            masked[key] = ""
        elif len(text) <= 6:
            masked[key] = "••••••"
        else:
            masked[key] = f"{text[:3]}••••{text[-3:]}"
    return masked


def sanitize_untrusted_input(text: str, max_length: int = 8000) -> Tuple[str, list[str]]:
    """Sanitize untrusted user/web/document input against prompt injection.

    Returns (cleaned_text, detected_flags).
    """
    if not text:
        return "", []
    cleaned = text.replace("\x00", "").strip()[:max_length]
    flags: list[str] = []
    for pattern in PROMPT_INJECTION_PATTERNS:
        if pattern.search(cleaned):
            flags.append(pattern.pattern)
            cleaned = pattern.sub("[REDACTED_SUSPICIOUS_DIRECTIVE]", cleaned)
    return cleaned, flags


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """Resolve and return the authenticated active User ORM instance."""
    from app.models.entities import User

    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a Bearer token.",
        )

    payload = decode_access_token(credentials.credentials)
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or deactivated.",
        )
    return user


def require_roles(allowed_roles: Iterable[str]):
    """FastAPI dependency enforcing role-based access control (RBAC)."""
    allowed = set(allowed_roles)

    def _checker(current_user=Depends(get_current_user)):
        if current_user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {', '.join(sorted(allowed))}.",
            )
        return current_user

    return _checker


class SlidingWindowRateLimiter:
    """In-memory per-client sliding window rate limiter."""

    def __init__(self, max_requests: int = 180, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)

    def check(self, client_key: str) -> Tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        bucket = self._buckets[client_key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= self.max_requests:
            retry_after = max(1, int(self.window_seconds - (now - bucket[0])))
            return False, retry_after
        bucket.append(now)
        return True, 0


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
