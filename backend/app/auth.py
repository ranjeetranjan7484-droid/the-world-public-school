from dataclasses import dataclass
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.config import get_settings


@dataclass(frozen=True)
class Principal:
    sub: str
    groups: frozenset[str]


bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache
def _jwks_client(issuer: str) -> PyJWKClient:
    return PyJWKClient(f"{issuer}/.well-known/jwks.json", cache_jwk_set=True)


def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Principal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid sign-in token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = get_settings()
    issuer = settings.auth_issuer
    if not issuer:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured.",
        )

    try:
        signing_key = _jwks_client(issuer).get_signing_key_from_jwt(credentials.credentials)
        claims = jwt.decode(
            credentials.credentials,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            issuer=issuer,
            audience=settings.supabase_jwt_audience,
            options={
                "require": ["exp", "iat", "sub", "role", "aud"],
            },
        )
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The sign-in token is invalid or expired.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None

    if claims.get("role") != "authenticated":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The sign-in token is not valid for an authenticated user.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    subject = claims.get("sub")
    if not isinstance(subject, str) or not subject:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid account token.")

    app_metadata = claims.get("app_metadata", {})
    roles = app_metadata.get("roles", []) if isinstance(app_metadata, dict) else []
    if not isinstance(roles, list) or not all(isinstance(role, str) for role in roles):
        roles = []
    return Principal(subject, frozenset(roles))


def require_group(group: str):
    def check_group(principal: Principal = Depends(get_current_principal)) -> Principal:
        if group not in principal.groups:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not permitted.")
        return principal

    return check_group
