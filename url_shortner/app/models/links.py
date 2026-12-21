from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base
from sqlalchemy import DateTime, ForeignKey, String
from datetime import datetime
from typing import TYPE_CHECKING
import uuid
from app.core.time import utc_now

if TYPE_CHECKING:
    from app.models.users import Users

class Links(Base):
    __tablename__ = "links"
    id : Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda:str(uuid.uuid4()))
    url:Mapped[str] = mapped_column(String, nullable=False)
    count:Mapped[int] = mapped_column(default=0, server_default="0")
    short_code:Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(),  default=utc_now, nullable=False)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    owner: Mapped["Users"] = relationship(back_populates="links")
    expires_at:Mapped[datetime | None]  = mapped_column(DateTime(), nullable=True)