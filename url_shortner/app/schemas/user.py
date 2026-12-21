from pydantic import BaseModel, ConfigDict, Field, EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    
    name:str = Field(max_length=254)
    password: str = Field(max_length=254)
    email: EmailStr = Field(max_length=254)
    

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : str
    name: str
    email:EmailStr
    created_at:datetime
    
    
