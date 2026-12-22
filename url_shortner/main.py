from fastapi import FastAPI
from app.database import engine, Base

from app.api.exception_handle import app_error_handler
from app.exceptions.base import AppError
from app.models.links import Links
from app.models.users import Users
from app.models.refresh_tokens import RefreshToken

from app.api.routes.links import router as link_router
from app.api.routes.users import router as user_router

app = FastAPI()

app.add_exception_handler(AppError, app_error_handler)

app.include_router(link_router)
app.include_router(user_router)

Base.metadata.create_all(bind=engine)