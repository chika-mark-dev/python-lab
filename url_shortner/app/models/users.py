from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from sqlalchemy import DateTime, String
from datetime import datetime
import uuid
from typing import TYPE_CHECKING
from app.core.time import utc_now

if TYPE_CHECKING:
    from app.models.links import Links
    from app.models.refresh_tokens import RefreshToken

class Users(Base):
    __tablename__ = "users"
    id :Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda:str(uuid.uuid4()))
    name:Mapped[str] = mapped_column(String, nullable=False)
    email:Mapped[str] = mapped_column(String(254), nullable=False, unique=True)
    password_hash:Mapped[str] = mapped_column(String, nullable=False)
    links: Mapped[list["Links"]] = relationship(back_populates="owner")
    created_at:Mapped[datetime] = mapped_column(DateTime(), default=utc_now, nullable=False)
    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(
    "RefreshToken",
    back_populates="user",
    cascade="all, delete-orphan"
)