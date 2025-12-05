from pydantic import BaseModel,Field
from datetime import datetime

class User(BaseModel):
    first_name:str
    last_name:str
    email:str
    transaction_pin:int
    password:str = Field(min_length=6) 
    
class UserResponse(BaseModel):
    email:str
    account_balance:int
    date_created:datetime
    transaction_pin:int

class UserUpdate(BaseModel):
    first_name:str
    last_name:str
    password:str
    date_updated:datetime = Field(exclude=True)

class UserLogin(BaseModel):
    email:str
    password:str




    

