import sqlalchemy.dialects.postgresql as pg
from sqlmodel import SQLModel, Field, Column, Relationship
from datetime import datetime, date
from typing import Optional 
import uuid

class User(SQLModel, table=True):
    __tablename__ = "users"
    
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID, 
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    username: str = Field(index=True, nullable=False)
    password_hashed: str = Field(nullable=False, exclude=True)
    email: str = Field(unique=True, nullable=False)
    first_name: str | None = Field(default=None)
    last_name: str | None = Field(default=None)
    role: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=False, server_default="user")
    )
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )
    updated_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )  

    books: list["Book"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})
    reviews: list["Review"] = Relationship(back_populates="user", sa_relationship_kwargs={"lazy": "selectin"})

    def __repr__(self): 
        return f"<User {self.username}>"
    



class Book(SQLModel, table=True):
    __tablename__ = "books"
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID, 
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    title: str
    author: str
    publisher: str
    published_date: date
    page_count: int
    language: str
    user_uid: uuid.UUID | None = Field(default=None, foreign_key="users.uid")
    created_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )
    updated_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )

    user: Optional["User"] = Relationship(back_populates="books", sa_relationship_kwargs={"lazy": "selectin"})
    reviews: list["Review"] = Relationship(back_populates="book", sa_relationship_kwargs={"lazy": "selectin"})

    def __repr__(self):
        return f"<Book {self.title}>"
    

class Review(SQLModel, table=True):
    __tablename__ = "reviews"
    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID, 
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    rating: int = Field(default=1, ge=1, le=10)
    review_text: str
    user_uid: uuid.UUID | None = Field(default=None, foreign_key="users.uid")
    book_uid: uuid.UUID | None = Field(default=None, foreign_key="books.uid")
    created_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )
    updated_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP, default=datetime.now)
    )

    user: Optional["User"] = Relationship(back_populates="reviews", sa_relationship_kwargs={"lazy": "selectin"})
    book: Optional["Book"] = Relationship(back_populates="reviews", sa_relationship_kwargs={"lazy": "selectin"})

    def __repr__(self):
        return f"<Review for book {self.book_uid} by user {self.user_uid}>"