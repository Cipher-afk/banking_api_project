from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import List

# from auth.db_models import Transactions


class Transfer(BaseModel):
    receivers_email: EmailStr
    amount: int

    @field_validator("amount")
    def check_amount(cls, value):
        if value < 0:
            raise ValueError("Can't send negative amount")
        return value

    pin: int


class TransferResponse(BaseModel):
    amount_transferred: int
    receivers_name: str
    message: str = Field(default="Transfer Successful")


class DepositResponse(BaseModel):
    users_email: EmailStr


class Deposit(BaseModel):
    amount: int

    @field_validator("amount")
    def check_amount(cls, value):
        if value < 0:
            raise ValueError("Can't send negative amount")
        return value

    pin: int


class GetTransaction(BaseModel):
    month: str
    year: int
