from fastapi import APIRouter, Depends, HTTPException
from banking_operations.models import *
from dependencies.authoriztion import AccessTokenBearer, RefreshTokenBearer
from auth.service import UserService
from sqlalchemy.ext.asyncio import AsyncSession
from auth.db_models import User
from .db_models import Transactions
from .banking_service import BankingService
from fastapi import Response, BackgroundTasks
from fastapi.responses import JSONResponse
from database.database_conn import get_session
from error import UserNotFound, TransactionNotFound
from mail import mail
from utils import send_transaction_message

router = APIRouter()
user_service = UserService()
banking_service = BankingService()


@router.post("/deposit")
async def get_account_info(
    deposit: Deposit,
    bg: BackgroundTasks,
    token_data: dict = Depends(AccessTokenBearer()),
    session: AsyncSession = Depends(get_session),
):
    deposit_data = deposit.model_dump()
    email = token_data["user"]["email"]
    user: User = await user_service.get_user_by_email(email=email, session=session)
    amount = deposit_data["amount"]
    pin = deposit_data["pin"]
    try:
        await banking_service.deposit(
            users_email=email, pin=pin, amount=amount, session=session
        )
        transaction = await banking_service.save_transactions(
            users_email=email,
            transaction_type="Deposit",
            amount_transferred=amount,
            receivers_email=email,
            session=session,
        )
        message = send_transaction_message(
            transaction_type="Deposit", amount=amount, receivers_email=email, user=user
        )
        bg.add_task(mail.send_message, message)
        return JSONResponse(content={"Success": True, "Amount_sent": amount})
    except Exception as error:
        await session.rollback()
        return JSONResponse(content={"Success": False, "Error": str(error)})


@router.post("/transfer")
async def transfer_amount(
    transfer_info: Transfer,
    bg: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
    token_data: dict = Depends(AccessTokenBearer()),
) -> Response:
    email = token_data["user"]["email"]
    pin = transfer_info.model_dump()["pin"]
    user: User = await user_service.get_user_by_email(email=email, session=session)
    transfer_data = transfer_info.model_dump()
    if pin == user.transaction_pin:
        receivers_email = transfer_data["receivers_email"]
        amount = transfer_data["amount"]
        try:
            await banking_service.transfer(
                email, receivers_email=receivers_email, amount=amount, session=session
            )
            transaction = await banking_service.save_transactions(
                users_email=email,
                transaction_type="Transfer",
                amount_transferred=amount,
                receivers_email=receivers_email,
                session=session,
            )
            message = send_transaction_message(
                transaction_type="Transfer",
                amount=amount,
                receivers_email=receivers_email,
                user=user,
            )
            bg.add_task(mail.send_message, message)
            return JSONResponse(
                content={
                    "message": f"{amount} Transfer Successful",
                    "receivers_email": receivers_email,
                }
            )
        except Exception as error:
            await session.rollback()
            return JSONResponse(content={"Success": False, "Error": str(error)})


@router.get("/transaction_history", response_model=List[Transactions])
async def get_transaction_history(
    session: AsyncSession = Depends(get_session),
    token_data: dict = Depends(AccessTokenBearer()),
):
    email = token_data["user"]["email"]
    if email is None:
        raise UserNotFound()
    transactions = await banking_service.get_transactions(
        users_email=email, session=session
    )
    if not transactions:
        raise TransactionNotFound()
    return transactions


@router.post("/get_transaction", response_model=List[Transactions])
async def get_transaction_by_date(
    transact_info: GetTransaction,
    session: AsyncSession = Depends(get_session),
    token_data: dict = Depends(AccessTokenBearer()),
):
    transaction = await banking_service.get_transaction(
        transact_info=transact_info, session=session
    )
    if transaction is None:
        raise TransactionNotFound()
    return transaction
