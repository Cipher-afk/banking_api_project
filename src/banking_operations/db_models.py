from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy import String, DATETIME
import uuid
from datetime import datetime
from typing import Optional
from auth import db_models


class Transactions(SQLModel, table=True):
    transaction_id: str = Field(
        sa_column=Column(
            String,
            nullable=False,
            unique=True,
            default=str(uuid.uuid4()),
            primary_key=True,
        )
    )
    senders_bank: str = Field(default="Kubank")
    receivers_bank: str = Field(default="Kubank")
    amount_transfered: int
    receivers_email: str
    type: str = Field(default="Deposit")
    date_transfered: str = Field(
        sa_column=Column(
            String, nullable=False, default=datetime.strftime(datetime.now(), "%B %Y")
        )
    )
    user_email: str = Field(foreign_key="users.email")
    user: Optional["db_models.User"] = Relationship(
        back_populates="transactions", sa_relationship_kwargs={"lazy": "selectin"}
    )
