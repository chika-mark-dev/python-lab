from pydantic import BaseModel
from pydantic import ConfigDict

class NoteIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title:str
    body: str
    
class NoteOut(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    id: int
    title: str
    body:str