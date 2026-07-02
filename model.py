from sqlmodel import SQLModel, Field
from typing import Optional

class User(SQLModel, table=True):
    id:Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    phone: str

class CreateUser(SQLModel):
    name: str
    email: str
    phone: str
    
class UpdateUser(SQLModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
