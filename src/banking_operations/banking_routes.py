from fastapi import APIRouter,Depends
from banking_operations.models import *
from dependencies.authoriztion import AccessTokenBearer,RefreshTokenBearer
from auth.service import UserService
from sqlalchemy.ext.asyncio import AsyncSession
from auth.db_models import User
from .banking_service import BankingService
from fastapi import Response
from fastapi.responses import JSONResponse
from database.database_conn import get_session

router = APIRouter()
user_service = UserService()
banking_service = BankingService()


@router.post("/deposit")
async def get_account_info(deposit:Deposit,token_data:dict = Depends(AccessTokenBearer()),session:AsyncSession=Depends(get_session)):
    deposit_data = deposit.model_dump()
    email = token_data['user']['email']
    amount = deposit_data['amount']
    pin = deposit_data['pin']
    try:
        await banking_service.deposit(users_email=email,pin=pin,amount=amount,session=session)
        return JSONResponse(
            content={
                "Success":True,
                "Amount_sent":amount
            }
        )
    except Exception as error:
        await session.rollback()
        return JSONResponse(
            content={
                "Success":False,
                "Error":str(error)
            }
        )


@router.post("/transfer")
async def transfer_amount(transfer_info:Transfer,session:AsyncSession = Depends(get_session),token_data:dict = Depends(AccessTokenBearer())) -> Response:
    email = token_data['user']['email']
    pin = transfer_info.model_dump()['pin']
    user:User = await user_service.get_user_by_email(email=email,session=session)
    transfer_data = transfer_info.model_dump()
    if pin == user.transaction_pin:
        receivers_email = transfer_data['receivers_email']
        amount = transfer_data['amount']
        try:
            await banking_service.transfer(
                email,
                receivers_email=receivers_email,
                amount=amount,
                session=session
                )
            return JSONResponse(content={
                "message":f"{amount} Transfer Successful",
                "receivers_email":receivers_email
            })
        except Exception as error:
            await session.rollback()
            return JSONResponse(
                content={
                    "Success":False,
                    "Error":str(error)
                }
            )

# @router.get("/transaction_history",response_model=TransactionResponse)
# async def get_transaction_history(token_data:dict = Depends(AccessTokenBearer)):
#     pass

