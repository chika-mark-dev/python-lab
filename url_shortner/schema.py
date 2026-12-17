from pydantic import BaseModel, ConfigDict


class LinksIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    url: str


class LinksOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    url: str
    short_code: str
    count: int