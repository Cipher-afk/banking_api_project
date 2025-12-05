from sqlmodel import SQLModel,Field,Column
from sqlalchemy import String,DATETIME
from datetime import datetime

class User(SQLModel,table=True):
    __tablename__ = "users"
    email:str = Field(sa_column=Column(
        String,
        nullable=False,
        unique=True,
        primary_key=True
    ))
    first_name:str
    last_name:str
    password_hash:str
    account_balance:int = Field(default=0,nullable=False)
    transaction_pin:int
    date_created:datetime = Field(sa_column=Column(
        DATETIME,
        nullable=False,
        default = datetime.now()
    ))