from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlmodel import SQLModel
from config import settings
from sqlalchemy.orm import sessionmaker

url = settings.DATABASE_URL
engine = create_async_engine(url=url,echo=True)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

async_session = sessionmaker(
    bind=engine,
    class_ = AsyncSession,
    expire_on_commit=False
)

async def get_session():
    async with async_session() as session:
        yield session
