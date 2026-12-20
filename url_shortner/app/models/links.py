from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from sqlalchemy import DateTime, String
from datetime import datetime, timezone
import uuid

class Links(Base):
    __tablename__ = "links"
    id : Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda:str(uuid.uuid4()))
    url:Mapped[str] = mapped_column(String, nullable=False)
    count:Mapped[int] = mapped_column(default=0)
    short_code:Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(),  default=lambda: datetime.now(timezone.utc))
    expires_at:Mapped[datetime | None]  = mapped_column(DateTime(), nullable=True)