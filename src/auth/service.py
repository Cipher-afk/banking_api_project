from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .db_models import User
from .models import User as User_md
from .models import UserLogin
from utils import hash_password

class UserService:
    async def get_users(self,session:AsyncSession):
        statement = select(User)
        results = await session.execute(statement)
        return results.scalars().all()

    async def get_user_by_email(self,email:str,session:AsyncSession):
        statement =select(User).where(User.email == email)
        result = await session.execute(statement)
        return result.scalars().first()

    async def signup(self,user_data:User_md,session:AsyncSession):
        user = user_data.model_dump()
        hashed_password = hash_password(user['password'])
        new_user = User(**user)
        setattr(new_user,"password_hash",hashed_password)
        session.add(new_user)
        await session.commit()
        return new_user

    async def login(self,user_data:UserLogin,session:AsyncSession):
        pass

    async def update_password(self,email:str,password:str,session:AsyncSession):
        user = await self.get_user_by_email(email=email)

   