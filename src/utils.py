from passlib.context import CryptContext
import jwt
from config import settings
from datetime import datetime,timedelta
import uuid
from jwt.exceptions import PyJWTError
import logging
from fastapi.responses import JSONResponse

JWT_TOKEN = settings.JWT_TOKEN
JWT_ALGORITHM = settings.JWT_ALGORITHM
ACCESS_EXPIRY = 3600

password_hash = CryptContext(
    schemes=['argon2']
)

def hash_password(password:str):
    hashed_password = password_hash.hash(password)
    return hashed_password

def verify_password(password:str,hashed_password:str):
    verified = password_hash.verify(password,hashed_password)
    return verified is not None

def encode_token(user_data:dict,expiry:datetime = None ,refresh:bool = False):
    payload = {}
    payload['user'] = user_data
    payload['exp'] = expiry.timestamp() if expiry is not None else (datetime.now()+timedelta(seconds=ACCESS_EXPIRY)).timestamp()
    payload['jti'] = str(uuid.uuid4())
    payload['refresh'] = refresh
    new_token = jwt.encode(payload=payload,key=JWT_TOKEN,algorithm=JWT_ALGORITHM)
    return new_token

def decode_token(token:str):
    try:
        token_data = jwt.decode(jwt=token,key=JWT_TOKEN,algorithms=[JWT_ALGORITHM]) 
    except PyJWTError as e:
        logging.exception(e)
        return None
    return token_data

def create_tokens(userdata:dict,refresh:bool = False,expiry:datetime = None):
    access_token = encode_token(userdata)
    refresh_token = encode_token(userdata,refresh=refresh,expiry=expiry)
    return JSONResponse(
        content={
            "access-token":access_token,
            'refresh-token':refresh_token,
            "user_info":userdata
            
    })

    


