
from app.services.token_service import (
    create_access_token,
    verify_access_token,
)
from app.services.token_rotation_service import (
    create_refresh_token,
    get_valid_refresh_token,
    revoke_refresh_token,
    revoke_token_family
)
from app.models.users import Users

def test_create_and_verify_access_token():
    user_id = "test-user-123"

    token = create_access_token(user_id)

    assert isinstance(token, str)

    payload = verify_access_token(token)

    assert payload["sub"] == user_id
    assert payload["type"] == "access"
    assert "exp" in payload


def test_invalid_access_token():
    try:
        verify_access_token("invalid.token.value")
        assert False, "Expected invalid token to be rejected"
    except ValueError:
        pass

def test_revoke_refresh_token(db, test_user):
    raw_token = create_refresh_token(
        db=db,
        user_id=test_user.id,
    )

    result = revoke_refresh_token(db, raw_token)

    assert result is True
    assert get_valid_refresh_token(db, raw_token) is None
    

def create_test_user(db_session):
    user = Users(
        name="Test User",
        email="test@example.com",
        password_hash="test-password-hash",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def test_revoke_refresh_token(db_session):
    user = create_test_user(db_session)

    raw_token = create_refresh_token(
        db=db_session,
        user_id=user.id,
    )

    result = revoke_refresh_token(db_session, raw_token)

    assert result is True
    assert get_valid_refresh_token(db_session, raw_token) is None


def test_revoke_already_revoked_token(db_session):
    user = create_test_user(db_session)

    raw_token = create_refresh_token(
        db=db_session,
        user_id=user.id,
    )

    first_result = revoke_refresh_token(db_session, raw_token)
    second_result = revoke_refresh_token(db_session, raw_token)

    assert first_result is True
    assert second_result is False


def test_revoke_token_family(db_session):
    user = create_test_user(db_session)
    family_id = "test-family-123"

    token_one = create_refresh_token(
        db_session,
        user.id,
        family_id,
    )

    token_two = create_refresh_token(
        db_session,
        user.id,
        family_id,
    )

    revoked_count = revoke_token_family(
        db_session,
        family_id,
    )

    assert revoked_count == 2
    assert get_valid_refresh_token(db_session, token_one) is None
    assert get_valid_refresh_token(db_session, token_two) is None