from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from pydantic import computed_field
from app.core.config import BASE_URL

class LinksIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    url: HttpUrl = Field(max_length=2048)
    user_id: str = Field(max_length=254)
    expires_in_days:int | None = Field(default=None, gt=0, le=3650)

class LinksOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    url: str
    short_code: str
    count: int
    created_at:datetime
    expires_at:datetime | None = None
    @computed_field
    @property
    def short_url(self) -> str:
        return f"{BASE_URL}/{self.short_code}"