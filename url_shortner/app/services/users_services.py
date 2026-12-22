from sqlalchemy.orm import Session
from app.exceptions.links import EmailAlreadyExistsError, InvalidCredentialsError
from sqlalchemy import select, update
from app.models.users import Users
from app.schemas.user import UserCreate, UserOut
from sqlalchemy.exc import IntegrityError
from  app.utils.password_utility import hash_password, verify_password
from app.schemas.auth import LoginRequest
from app.services.token_service import create_access_token, verify_access_token
from app.services.token_rotation_service import create_refresh_token, rotate_refresh_token, revoke_refresh_token

def create_user(user_data:UserCreate, db:Session):
    if db.scalar(select(Users).where(Users.email == user_data.email)):
        raise EmailAlreadyExistsError("User with this email exist")
    
    password_hash = hash_password(user_data.password)
    
    new_user = Users(
        name=user_data.name,
        email=user_data.email,
        password_hash=password_hash 
    )
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError as exc:
        db.rollback()
        raise EmailAlreadyExistsError("User with this email exist") from exc
    except Exception:
        db.rollback()
        raise
    
def login(user_data:LoginRequest, db:Session):
    user = db.scalar(select(Users).where(Users.email == user_data.email))
    if not user:
        raise InvalidCredentialsError("Invalid email or password")
    password_verification = verify_password(user_data.password, user.password_hash)
    if not password_verification:
        raise InvalidCredentialsError("Invalid email or password")
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(db, user.id)
    return {
    "access_token": access_token,
    "refresh_token": refresh_token,
    "token_type": "bearer"
}

def refresh_token_service(raw_token: str, db: Session):
    result = rotate_refresh_token(db, raw_token)

    if result is None:
        raise InvalidCredentialsError("Invalid or expired refresh token")

    new_refresh_token, user_id = result

    access_token = create_access_token(user_id)

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }
    
def logout(raw_token: str, db: Session):
    revoke_refresh_token(db, raw_token)

    return {
        "message": "Successfully logged out"
    }
    