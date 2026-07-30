from pydantic import BaseModel, Field
import uuid
from datetime import datetime
from typing import Optional

class ReviewModel(BaseModel):
    uid: uuid.UUID
    rating: int
    review_text: str
    user_uid: uuid.UUID | None 
    book_uid: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=10)
    review_text: str = Field(min_length=1, max_length=512)
    
    