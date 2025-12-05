from fastapi import APIRouter,Depends,HTTPException,status
from .models import User,UserResponse,UserLogin,UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from database.database_conn import get_session
from .service import UserService
from utils import create_tokens,encode_token,verify_password
from fastapi.responses import JSONResponse
from datetime import datetime,timedelta
from dependencies.authoriztion import AccessTokenBearer

router = APIRouter()
service = UserService()
REFRESH_EXPIRY = datetime.now()+timedelta(days=2)

@router.get("/get_user",response_model=UserResponse)
async def get_user(session:AsyncSession = Depends(get_session),token_data:dict = Depends(AccessTokenBearer())):
    email = token_data['user']['email']
    user = await service.get_user_by_email(email=email,session=session)
    return user

@router.post("/signup",response_model=UserResponse)
async def signup(user:User,session:AsyncSession = Depends(get_session)) -> JSONResponse:
    try:
        new_user = await service.signup(user,session)
        user_data = {
            "email":new_user.email,
            "username":new_user.account_balance
            }
        response = create_tokens(userdata=user_data,refresh=True,expiry=REFRESH_EXPIRY)
        #refresh = True and expiry = REFRESH_EXPIRY are only for the refresh tokens
        return response
    except Exception as e:
        print(f"Error:{e}")
        await session.rollback()
    


@router.post("/login",response_model=UserResponse)
async def login(user_login:UserLogin,session:AsyncSession = Depends(get_session)):
    user_info = user_login.model_dump()
    email = user_info['email']
    password = user_info['password']
    user = await service.get_user_by_email(email=email,session=session)
    user_data = {
        "email":user.email,
        "username":user.first_name
        }
    print(user.password_hash)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="User not found")
    verified = verify_password(password,user.password_hash)
    if not verified:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Password  incorrect")
    response = create_tokens(userdata=user_data,refresh=True,expiry=REFRESH_EXPIRY)
    return response


    

