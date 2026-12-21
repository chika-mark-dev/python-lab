from sqlalchemy.orm import Session
from app.exceptions.links import EmailAlreadyExistsError, PermissionDeniedError, AuthenticationRequiredError,UserNotFoundError, InvalidCredentialsError
from sqlalchemy import select, update
from app.models.users import Users
from app.schemas.user import UserCreate, UserOut
from sqlalchemy.exc import IntegrityError
from  app.utils.password_utility import hash_password, verify_password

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
    