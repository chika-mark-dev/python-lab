from fastapi import FastAPI
from app.database import engine, Base

from app.api.routes.links import router as link_router
app = FastAPI()

app.include_router(link_router)

Base.metadata.create_all(bind=engine)
