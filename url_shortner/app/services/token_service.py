
from datetime import timedelta

import jwt
from jwt import InvalidTokenError

from app.core.config import (
    JWT_SECRET_KEY,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.core.time import utc_now


ALGORITHM = "HS256"


def create_access_token(user_id: str) -> str:
    expires_at = utc_now() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": user_id,
        "exp": expires_at,
        "type": "access",
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return token


def verify_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")

        if not payload.get("sub"):
            raise InvalidTokenError("Missing subject")

        return payload

    except InvalidTokenError as exc:
        raise ValueError(
            "Invalid or expired access token"
        ) from exc
