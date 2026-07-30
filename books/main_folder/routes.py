from fastapi import APIRouter, status, Depends
from fastapi.exceptions import HTTPException
from .schemas import Book as BookSchema, BookCreate, BookUpdate, BookDetailModel
from ..db.models import Book 
from ..db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import BookService
from typing import Annotated
import uuid
from ..auth.dependencies import AccessTokenBearer, RoleChecker
from ..errors import BookNotFound


router = APIRouter(prefix="/books", tags=["Books"]) 
service = BookService()
access_token_bearer = AccessTokenBearer()
role_checker = Depends(RoleChecker(["admin", "user"]))

@router.get("/", response_model=list[BookSchema], dependencies=[role_checker]) 
async def get_all_books(
    session: Annotated[AsyncSession, Depends(get_session)],
    token_details: Annotated[dict, Depends(access_token_bearer)]
):
    books = await service.get_all_books(session)
    return books

@router.get("/user/{user_uid}", response_model=list[BookSchema], dependencies=[role_checker]) 
async def get_my_books(
    session: Annotated[AsyncSession, Depends(get_session)],
    token_details: Annotated[dict, Depends(access_token_bearer)],
    user_uid: str
):
    books = await service.get_user_books(session, user_uid)
    return books

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=BookSchema, dependencies=[role_checker])
async def create_book(
    session: Annotated[AsyncSession, Depends(get_session)],
    book_data: BookCreate,
    token_details: Annotated[dict, Depends(access_token_bearer)]
):
    user_uid = token_details.get("user")["user_uid"]
    new_book = await service.create_book(session, book_data, user_uid)
    return new_book


@router.get("/{book_uid}", dependencies=[role_checker], response_model=BookDetailModel)
async def get_one_book(
    session: Annotated[AsyncSession, Depends(get_session)],
    book_uid: uuid.UUID,
    token_details: Annotated[dict, Depends(access_token_bearer)]
):
    book = await service.get_book(session, book_uid)
    if not book:
        # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
        raise BookNotFound()
    return book
    
@router.patch("/{book_uid}", dependencies=[role_checker])
async def update_book(
    update_data: BookUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    book_uid: uuid.UUID,
    token_details: Annotated[dict, Depends(access_token_bearer)]
):
    updated_book = await service.update_book(session, update_data, book_uid)
    if not updated_book:
        # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
        raise BookNotFound()
    return updated_book


@router.delete("/{book_uid}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[role_checker])
async def delete_book(
    session: Annotated[AsyncSession, Depends(get_session)],
    book_uid: uuid.UUID,
    token_details: Annotated[dict, Depends(access_token_bearer)]
):
    deleted_book = await service.delete_book(session, book_uid)
    if not deleted_book:
        # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
        raise BookNotFound()
    return {'message': 'Book deleted successfully'}
    
    
