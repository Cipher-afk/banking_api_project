from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from auth.db_models import User
from fastapi import HTTPException,status
from auth.service import UserService
from fastapi.responses import JSONResponse 
from banking_operations.db_models import Transactions
from banking_operations.models import GetTransaction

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

    async def save_transactions(self,transaction_type:str,amount_transferred:int,receivers_email:str,session:AsyncSession):
        transaction = Transactions()
        transaction.amount_transfered = amount_transferred
        transaction.receivers_email = receivers_email
        if type is not "Deposit":
            transaction.type = transaction_type
        print(f"Type-Received:{transaction_type}")
        session.add(transaction)
        await session.commit()
        return transaction
    
    async def get_transaction(self,transact_info:GetTransaction,session:AsyncSession):
        transact_data = transact_info.model_dump()
        month:str = transact_data['month'].title()
        year:int = transact_data['year']
        date = f"{month} {year}"
        statement = select(Transactions).where(Transactions.date_transfered == date)
        result = await session.execute(statement=statement)
        transaction = result.scalars().all()
        return transaction
    
    async def get_transactions(self,session:AsyncSession):
        statement = select(Transactions)
        result = await session.execute(statement)
        transactions = result.scalars().all()
        return transactions



        
    
 
            
    
    
