from passlib.context import CryptContext
import jwt
from config import settings
from datetime import datetime, timedelta
import uuid
from jwt.exceptions import PyJWTError
import logging
from fastapi.responses import JSONResponse
from itsdangerous import URLSafeTimedSerializer
import logging
from auth.db_models import User
from mail import create_message

JWT_KEY = settings.JWT_KEY
JWT_ALGORITHM = settings.JWT_ALGORITHM
ACCESS_EXPIRY = 3600

password_hash = CryptContext(schemes=["argon2"])
serializer = URLSafeTimedSerializer(secret_key=JWT_KEY, salt="email verifier")


def hash_password(password: str):
    hashed_password = password_hash.hash(password)
    return hashed_password


def verify_password(password: str, hashed_password: str):
    verified = password_hash.verify(password, hashed_password)
    return verified


def encode_token(user_data: dict, expiry: datetime = None, refresh: bool = False):
    payload = {}
    payload["user"] = user_data
    payload["exp"] = (
        expiry.timestamp()
        if expiry is not None
        else (datetime.now() + timedelta(seconds=ACCESS_EXPIRY)).timestamp()
    )
    payload["jti"] = str(uuid.uuid4())
    payload["refresh"] = refresh
    new_token = jwt.encode(payload=payload, key=JWT_KEY, algorithm=JWT_ALGORITHM)
    return new_token


def decode_token(token: str):
    try:
        token_data = jwt.decode(jwt=token, key=JWT_KEY, algorithms=[JWT_ALGORITHM])
    except PyJWTError as e:
        logging.exception(e)
        return None
    return token_data


def create_tokens(userdata: dict, refresh: bool = False, expiry: datetime = None):
    access_token = encode_token(userdata)
    refresh_token = encode_token(userdata, refresh=refresh, expiry=expiry)
    response = {
        "access-token": access_token,
        "refresh-token": refresh_token,
        "user_info": userdata,
    }
    return response


def create_safe_token(data: dict):
    token = serializer.dumps(obj=data, salt="email verifier")
    # Salt cannot be anything bro your salt has to be the same for your serializer and dumps
    return token


def decode_safe_token(token: str):
    try:
        token_data = serializer.loads(token)
        return token_data
    except Exception as e:
        logging.error(str(e))
        return None


def send_verification_message(token: str, user: User):
    link = f"http://localhost:8000/auth/verify/{token}"
    subject = "Welcome To Kupay"
    body = f"<p> Please click on the <a href = {link}>link<a> to verify your account<p>"
    message = create_message(recipents=[user.email], subject=subject, body=body)
    return message


def send_transaction_message(
    transaction_type: str, amount: int, receivers_email: str, user: User
):
    subject = "Transaction Approved"
    body = f"<p>{transaction_type} amount of {amount} sent successfully to: {receivers_email}"
    message = create_message(recipents=[user.email], subject=subject, body=body)
    return message


if __name__ == "__main__":
    token = create_safe_token({"email": "ajaokudos34@gmail.com"})
    print(token)
    print("decoding......")
    token_data = decode_safe_token(token=token)
    print(token_data)
