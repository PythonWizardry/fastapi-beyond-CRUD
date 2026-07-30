from pydantic import BaseModel, Field
import uuid
from datetime import datetime
from ..main_folder.schemas import Book
from ..reviews.schemas import ReviewModel

class UserCreateModel(BaseModel):
    username: str = Field(max_length=17)
    email: str = Field(max_length=40)
    password: str = Field(min_length=6, max_length=72)
    first_name: str | None = Field(default=None, max_length=16)
    last_name: str | None = Field(default=None, max_length=16)

class UserModel(BaseModel):
    uid: uuid.UUID
    username: str
    password_hashed: str
    email: str 
    first_name: str | None 
    last_name: str | None 
    is_verified: bool 
    created_at: datetime 
    updated_at: datetime

class UserBookModel(UserModel):
    books: list[Book]
    reviews: list[ReviewModel]

class UserLoginModel(BaseModel):
    email: str = Field(max_length=40)
    password: str = Field(min_length=6, max_length=72)


class EmailModel(BaseModel):
    addresses: list[str]

class PasswordResetRequestModel(BaseModel):
    email: str = Field(max_length=50)

class PasswordResetModel(BaseModel):
    new_password: str = Field(min_length=6, max_length=72)
    confirm_new_password: str = Field(min_length=6, max_length=72)
    