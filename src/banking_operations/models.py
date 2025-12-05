from pydantic import BaseModel,Field
from typing import List
from .db_models import Transactions

class Transfer(BaseModel):
    receivers_email:str
    amount:int
    pin:int

class TransferResponse(BaseModel):
    amount_transferred:int
    receivers_name:str
    message:str = Field(default="Transfer Successful")

class DepositResponse(BaseModel):
    users_email:str

class Deposit(BaseModel):
    amount:int
    pin:int

class TransactionResponse(BaseModel):
    transactions:List[Transactions]


