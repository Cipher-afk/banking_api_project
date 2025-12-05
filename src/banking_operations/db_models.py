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
    senders_bank:str
    receivers_bank:str
    amount_transfered:int
    receivers_email:str
    date_transfered:datetime = Field(sa_column=Column(
        DATETIME,
        nullable=False,
        default = datetime.now()
    ))

