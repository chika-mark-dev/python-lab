from fastapi import APIRouter,Depends
from app.schemas.user import UserCreate, UserOut
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.users_services import create_user

router = APIRouter()

@router.post("/sign_up", status_code=201, response_model=UserOut)
def create_user_route(user_data:UserCreate, db:Session=Depends(get_db)):
    return create_user(user_data, db)