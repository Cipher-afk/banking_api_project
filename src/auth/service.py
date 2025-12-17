from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .db_models import User
from .models import User as User_md
from utils import hash_password
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from error import UserNotFound


class UserService:
    async def get_users(self, session: AsyncSession):
        statement = select(User)
        results = await session.execute(statement)
        return results.scalars().all()

    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)
        result = await session.execute(statement)
        return result.scalars().first()

    async def signup(self, user_data: User_md, session: AsyncSession):
        user = user_data.model_dump()
        hashed_password = hash_password(user["password"])
        new_user = User(**user)
        setattr(new_user, "password_hash", hashed_password)
        session.add(new_user)
        await session.commit()
        return new_user

    # async def login(self,user_login:UserLogin,session:AsyncSession):
    #     user_info = user_login.model_dump()
    #     email = user_info['email']
    #     password = user_info['password']
    #     user = await self.get_user_by_email(email=email,session=session)
    #     user_data = {
    #         "email":user.email,
    #         "username":user.first_name
    #         }
    #     print(user.password_hash)
    #     if user is None:
    #         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    #     verified = verify_password(password,user.password_hash)
    #     if not verified:
    #         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Password  incorrect")
    #     response = create_tokens(userdata=user_data,refresh=True,expiry=REFRESH_EXPIRY)
    #     return response

    async def update_info(self, user: User, info: dict, session: AsyncSession):
        for key, value in info.items():
            setattr(user, key, value)
        await session.commit()
        return JSONResponse(content={"Info_Updated": "Successfully"})
