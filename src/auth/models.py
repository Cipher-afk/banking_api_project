from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import List
from banking_operations import db_models


class User(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    transaction_pin: int
    password: str = Field(min_length=6)


class UserResponse(BaseModel):
    email: EmailStr
    account_balance: int
    date_created: datetime
    transaction_pin: int
    transactions: List["db_models.Transactions"]


class UserUpdate(BaseModel):
    first_name: str
    last_name: str
    password: str
    date_updated: datetime = Field(exclude=True)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class ResetPassword(BaseModel):
    new_password: str
    confirm_password: str
