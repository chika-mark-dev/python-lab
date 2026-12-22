
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserOut
from app.schemas.auth import (
    LoginRequest,
    RefreshTokenRequest,
    LogoutRequest,
    TokenResponse,
    LogoutResponse,
)
from app.services.users_services import create_user, login,logout,refresh_token_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/sign_up", status_code=201, response_model=UserOut)
def create_user_route(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    return create_user(user_data, db)


@router.post("/login", response_model=TokenResponse)
def login_route(
    user_data: LoginRequest,
    db: Session = Depends(get_db),
):
    return login(user_data, db)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token_route(
    user_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    return refresh_token_service(user_data.refresh_token, db)


@router.post("/logout", response_model=LogoutResponse)
def logout_route(
    user_data: LogoutRequest,
    db: Session = Depends(get_db),
):
    return logout(user_data.refresh_token, db)
