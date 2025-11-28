from pydantic import BaseModel,Field
from datetime import datetime

class User(BaseModel):
    first_name:str
    last_name:str
    username:str
    email:str
    password:str = Field(min_length=6) 
    
class UserResponse(BaseModel):
    username:str
    email:str
    date_created:datetime

class UserUpdate(BaseModel):
    first_name:str
    last_name:str
    password:str
    date_updated:datetime = Field(exclude=True)

class UserLogin(BaseModel):
    email:str
    password:str




    

