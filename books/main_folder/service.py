from sqlmodel.ext.asyncio.session import AsyncSession
from .schemas import BookCreate, BookUpdate
from sqlmodel import select, desc
from ..db.models import Book
import uuid


class BookService():
    async def get_all_books(self, session: AsyncSession):
        statement = select(Book).order_by(desc(Book.uid))
        result = await session.exec(statement)
        return result.all()

    async def get_book(self, session: AsyncSession, book_id: uuid.UUID):
        statement = select(Book).where(Book.uid == book_id)
        result = await session.exec(statement)
        my_book = result.first()
        
        return my_book if my_book is not None else None
    
    async def get_user_books(self, session: AsyncSession, user_uid: str):
        statement = select(Book).where(Book.user_uid == user_uid).order_by(desc(Book.uid))
        result = await session.exec(statement)
        return result.all()

    async def create_book(self, session: AsyncSession, book_data: BookCreate, user_uid: str):
        book_data_dict = book_data.model_dump()
        new_book = Book(**book_data_dict)

        new_book.user_uid = user_uid

        session.add(new_book)
        await session.commit()
        await session.refresh(new_book)

        return new_book

    async def update_book(self, session: AsyncSession, book_update: BookUpdate, book_id: str):
        book_to_update = await self.get_book(session, book_id)

        if not book_to_update:
            return None
            
        update_data_book = book_update.model_dump(exclude_unset=True)
        book_to_update.sqlmodel_update(update_data_book)
        
        await session.commit()
        await session.refresh(book_to_update)
        return book_to_update

    async def delete_book(self, session: AsyncSession, book_id: str):
        book_to_delete = await self.get_book(session, book_id)

        if book_to_delete is not None:
            await session.delete(book_to_delete)
            await session.commit()
            return {"message": "Book deleted successfully"}
        else:
            return None