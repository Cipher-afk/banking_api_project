from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from auth.db_models import User
from fastapi import HTTPException,status
from auth.service import UserService
from fastapi.responses import JSONResponse 

service = UserService()

class BankingService:
    async def get_current_balance(self,email:str,session:AsyncSession):
        statement = select(User).where(email==User.email)
        result = await session.execute(statement=statement)
        user = result.scalars().first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User does not exist")
        account_balance = user.account_balance
        return account_balance
    
    async def transfer(self,users_email:str,receivers_email:str,amount:int,session:AsyncSession):
        receiver = await service.get_user_by_email(receivers_email,session)
        user = await service.get_user_by_email(email=users_email,session=session)
        if receiver is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
        current_amount = await self.get_current_balance(email=users_email,session=session)
        if amount > current_amount:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Insufficient Funds")
        receiver.account_balance+=amount
        user.account_balance-=amount
        await session.commit()

    async def deposit(self,users_email:str,pin:int,amount:int,session:AsyncSession):
        user = await service.get_user_by_email(users_email,session)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
        user.account_balance+=amount
        await session.commit()

        
    
 
            
    
    
