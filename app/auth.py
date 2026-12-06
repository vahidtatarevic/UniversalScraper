import hashlib
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from app.config import SECRET

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
password_hash = PasswordHash.recommended()


def create_token(username, purpose="access", minutes=30, **claims):
    expires = datetime.now(UTC) + timedelta(minutes=minutes)
    payload = {"sub": username, "purpose": purpose, "exp": expires, **claims}
    return jwt.encode(payload, SECRET, algorithm="HS256")


def decode_token_payload(token, purpose):
    """Return all claims of a token, or raise jwt.InvalidTokenError.

    Raises for bad signatures, expired tokens and tokens issued for a
    different purpose (e.g. a verification token used as an access token).
    """
    payload = jwt.decode(token, SECRET, algorithms=["HS256"])
    if payload.get("purpose") != purpose:
        raise jwt.InvalidTokenError("Token was issued for a different purpose")
    return payload


def decode_token(token, purpose):
    """Return the username from a token, or raise jwt.InvalidTokenError."""
    return decode_token_payload(token, purpose)["sub"]


def current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    try:
        return decode_token(token, "access")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def password_fingerprint(hashed_password):
    # A short hash of the current password hash: changes whenever the password does.
    return hashlib.sha256((hashed_password or "").encode()).hexdigest()[:16]
