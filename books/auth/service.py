from ..db.models import User
from .schemas import UserCreateModel
from .utils import get_password_hash, verify_password
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select



class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        result = await session.exec(statement)
        user = result.first()
        return user
    
    async def user_exists(self, email: str, session: AsyncSession):
        user = await self.get_user_by_email(email, session)

        return True if user is not None else False
    
    async def create_user(self, user_data: UserCreateModel, session: AsyncSession):
        user = User(**user_data.model_dump())
        user.password_hashed = get_password_hash(user_data.password)
        user.role = "user"
        
        session.add(user)
        await session.commit()
        await session.refresh(user)


        return user
    
    async def update_user(self, user: User, user_data: dict, session: AsyncSession):
        user.sqlmodel_update(user_data)
        await session.commit()
        await session.refresh(user)
        return user

    async def delete_user(self, user:User, session: AsyncSession):
        await session.delete(user)
        await session.commit()
        return True

