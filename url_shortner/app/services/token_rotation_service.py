
import hashlib
import secrets
import uuid
from datetime import timedelta

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy import update

from app.core.time import utc_now
from app.models.refresh_tokens import RefreshToken


REFRESH_TOKEN_EXPIRE_DAYS = 7


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(64)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_refresh_token(
    db: Session,
    user_id: str,
    family_id: str | None = None,
) -> str:
    raw_token = generate_refresh_token()

    token_record = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        family_id=family_id or str(uuid.uuid4()),
        expires_at=utc_now() + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        ),
    )

    db.add(token_record)
    db.commit()

    return raw_token


def get_valid_refresh_token(
    db: Session,
    raw_token: str,
) -> RefreshToken | None:
    token_hash = hash_refresh_token(raw_token)

    statement = select(RefreshToken).where(
        RefreshToken.token_hash == token_hash
    )

    token_record = db.scalar(statement)

    if token_record is None:
        return None

    if token_record.revoked_at is not None:
        return None

    if token_record.expires_at <= utc_now():
        return None

    return token_record


def rotate_refresh_token(
    db: Session,
    raw_token: str,
) -> str | None:
    token_hash = hash_refresh_token(raw_token)

    token_record = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
    )

    if token_record is None:
        return None

    # Detect reuse of an already revoked token.
    if token_record.revoked_at is not None:
        db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == token_record.family_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=utc_now())
        )
        db.commit()
        return None

    if token_record.expires_at <= utc_now():
        return None

    # Revoke the old token.
    token_record.revoked_at = utc_now()

    # Generate its replacement in the same family.
    new_raw_token = generate_refresh_token()

    new_record = RefreshToken(
        user_id=token_record.user_id,
        token_hash=hash_refresh_token(new_raw_token),
        family_id=token_record.family_id,
        expires_at=utc_now() + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        ),
    )

    db.add(new_record)
    db.flush()

    token_record.replaced_by_id = new_record.id

    db.commit()

    return new_raw_token


def revoke_refresh_token(
    db: Session,
    raw_token: str,
) -> bool:
    token_hash = hash_refresh_token(raw_token)

    result = db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=utc_now())
    )

    db.commit()

    return result.rowcount > 0

