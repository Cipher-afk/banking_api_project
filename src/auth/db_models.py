from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy import String, DATETIME
from datetime import datetime
from typing import List
from banking_operations import db_models


class User(SQLModel, table=True):
    __tablename__ = "users"
    email: str = Field(
        sa_column=Column(String, nullable=False, unique=True, primary_key=True)
    )
    first_name: str
    last_name: str
    password_hash: str
    is_verified: bool = Field(sa_column=Column(server_default="false"))
    role: str = Field(sa_column=Column(String, server_default="user"))
    account_balance: int = Field(default=0, nullable=False)
    transaction_pin: int
    date_created: datetime = Field(
        sa_column=Column(DATETIME, nullable=False, default=datetime.now())
    )
    transactions: List["db_models.Transactions"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )


# class Transactions(SQLModel, table=True):
#     transaction_id: str = Field(
#         sa_column=Column(
#             String,
#             nullable=False,
#             unique=True,
#             default=str(uuid.uuid4()),
#             primary_key=True,
#         )
#     )
#     senders_bank: str = Field(default="Kubank")
#     receivers_bank: str = Field(default="Kubank")
#     amount_transfered: int
#     receivers_email: str
#     type: str = Field(default="Deposit")
#     date_transfered: str = Field(
#         sa_column=Column(
#             String, nullable=False, default=datetime.strftime(datetime.now(), "%B %Y")
#         )
#     )
#     user_email: str = Field(foreign_key="users.email")
#     user: Optional["User"] = Relationship(
#         back_populates="transaction", sa_relationship_kwargs={"lazy": "selectin"}
#     )
