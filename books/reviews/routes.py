from fastapi import APIRouter
from typing import Annotated
from ..db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi.exceptions import HTTPException
from fastapi import status, Depends
from ..auth.dependencies import AccessTokenBearer, get_current_user
from .schemas import ReviewCreate
from .service import ReviewService
from ..db.models import User

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

access_token_bearer = AccessTokenBearer()
review_service = ReviewService()

@router.post("/book/{book_uid}")
async def add_review_to_book(
    session: Annotated[AsyncSession, Depends(get_session)],
    book_uid: str,
    current_user: Annotated[User, Depends(get_current_user)],
    review_data: ReviewCreate
):

    new_review = await review_service.add_review_to_book(
        user_email=current_user.email,
        book_uid=book_uid,
        review_data=review_data,
        session=session
    )
    return new_review

