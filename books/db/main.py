from sqlmodel import create_engine, text, SQLModel
from ..config import settings
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from .models import Book
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker


# engine = AsyncEngine(
#     create_engine(
#         settings.DATABASE_URL, 
#         echo=True,
#         future=True
#     )
# )

# new more modernn way below

engine = create_async_engine(
    settings.DATABASE_URL, 
    # echo=True,  #* shows sql code
    echo=False,
    future=True
)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
        print("Tables created")



async def get_session():
    # async_sessionmaker is the modern, recommended way for SQLAlchemy 2.0+
    Session = async_sessionmaker(
        bind=engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )
    
    async with Session() as session:
        yield session
