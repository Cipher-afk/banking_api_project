from sqlmodel import SQLModel,Field,Column
from sqlalchemy import String,DATETIME
import uuid
from datetime import datetime

class Transactions(SQLModel,table=True):
    transaction_id:str = Field(sa_column=Column(
       String,
       nullable=False,
       unique=True,
       default=str(uuid.uuid4()),
       primary_key = True
    ))
    senders_bank:str = Field(default="Kubank")
    receivers_bank:str = Field(default="Kubank")
    amount_transfered:int
    receivers_email:str
    type:str = Field(default="Deposit")
    date_transfered:str = Field(sa_column=Column(
        String,
        nullable=False,
        default = datetime.strftime(datetime.now(),"%B %Y")
    ))

