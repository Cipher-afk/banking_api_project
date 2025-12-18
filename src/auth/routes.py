from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from .models import User, UserResponse, UserLogin, UserUpdate, ResetPassword
from sqlalchemy.ext.asyncio import AsyncSession
from database.database_conn import get_session
from .service import UserService
from utils import (
    create_tokens,
    encode_token,
    verify_password,
    create_safe_token,
    decode_safe_token,
    send_verification_message,
    hash_password,
)
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
from dependencies.authoriztion import AccessTokenBearer, RefreshTokenBearer, RoleChecker
from dependencies.redis import add_to_blacklist
from error import UserNotFound, PasswordIncorrect, RefreshTokenError, InvalidToken
from mail import mail, create_message

roles = ["admin"]
router = APIRouter()
service = UserService()
role_checker = RoleChecker(roles=roles)
REFRESH_EXPIRY = datetime.now() + timedelta(days=2)


@router.get(
    "/get_user", response_model=UserResponse, dependencies=[Depends(role_checker)]
)
async def get_user(
    session: AsyncSession = Depends(get_session),
    token_data: dict = Depends(AccessTokenBearer()),
):
    email = token_data["user"]["email"]
    user = await service.get_user_by_email(email=email, session=session)
    if user is None:
        raise UserNotFound()
    return user


@router.post("/signup")
async def signup(
    user: User, bg: BackgroundTasks, session: AsyncSession = Depends(get_session)
) -> JSONResponse:
    try:
        new_user = await service.signup(user, session)
        if new_user is None:
            raise UserNotFound()
        user_data = {
            "email": new_user.email,
            "username": new_user.account_balance,
            "role": new_user.role,
        }
        response = create_tokens(
            userdata=user_data, refresh=True, expiry=REFRESH_EXPIRY
        )
        """
        This is the part where i send the user a link to verify the email
        """
        token = create_safe_token({"email": new_user.email})
        message = send_verification_message(token=token, user=user)
        bg.add_task(mail.send_message, message)
        # refresh = True and expiry = REFRESH_EXPIRY are only for the refresh tokens
        return JSONResponse(
            content={
                "Verification_status": "False",
                "Resolution": "Please check your email to confirm verification",
                "tokens": response,
            }
        )
    except Exception as e:
        print(f"Error:{e}")
        await session.rollback()


@router.post("/login")
async def login(
    user_login: UserLogin,
    bg: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    user_info = user_login.model_dump()
    email = user_info["email"]
    password = user_info["password"]
    user = await service.get_user_by_email(email=email, session=session)
    user_data = {"email": user.email, "username": user.first_name}

    if user is None:
        raise UserNotFound()

    verified = verify_password(password, user.password_hash)

    if not verified:
        raise PasswordIncorrect()
    response = create_tokens(userdata=user_data, refresh=True, expiry=REFRESH_EXPIRY)

    if user.is_verified == "false":
        token = create_safe_token({"email": user.email})
        message = send_verification_message(token=token, user=user)
        bg.add_task(mail.send_message, message)
        return JSONResponse(
            content={
                "Verification_status": "False",
                "Resolution": "Please check your email to confirm verification",
                "tokens": response,
            }
        )

    return response


@router.get("/verify/{token}")
async def verify_token(token: str, session: AsyncSession = Depends(get_session)):
    token_data = decode_safe_token(token=token)
    if token_data is None:
        raise InvalidToken()
    email = token_data["email"]
    user = await service.get_user_by_email(email=email, session=session)
    if user is None:
        raise UserNotFound()
    response = await service.update_info(
        user=User, info={"is_verified": "true"}, session=session
    )
    return response


@router.post("/password_reset")
async def reset_password(
    password: str,
    bg: BackgroundTasks,
    token_data: dict = Depends(AccessTokenBearer()),
    session: AsyncSession = Depends(get_session),
):
    email = token_data["user"]["email"]
    if email is None:
        raise UserNotFound()
    user = await service.get_user_by_email(email, session=session)
    password_hash = user.password_hash
    if verify_password(password=password, password_hash=password_hash):
        link = "http://localhost:800/auth/verify/password_reset"
        subject = "<h1>Password Verification</h1>"
        body = f"<p>Click on the <a href={link}>link</a> to reset passsword</p>"
        message = create_message(recipents=[email], subject=subject, body=body)
        bg.add_task(mail.send_message, message)
        return JSONResponse(
            content={
                "message": "Check Your Email For Password Resent Link",
            },
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


@router.post("/verify/password_reset/{token}")
async def verify_reset_password(
    token: str,
    ResetPassword: ResetPassword,
    session: AsyncSession = Depends(get_session),
):
    token_data = decode_safe_token(token=token)
    if token_data is None:
        raise InvalidToken()
    email = token_data["email"]
    password_data = ResetPassword.model_dump()
    new_password = password_data["new_password"]
    confirm_password = password_data["confirm_passsword"]
    if new_password != confirm_password:
        raise PasswordIncorrect()
    new_password_hash = hash_password(new_password)
    user = await service.get_user_by_email(email=email, session=session)
    if user is None:
        raise UserNotFound()
    await service.update_info(
        user=user, info={"password_hash": new_password_hash}, session=session
    )
    return JSONResponse(content={"password_reset": "Successful"}, status_code=200)


@router.get("/logout")
async def logout(token_data: dict = Depends(AccessTokenBearer())):
    jti = token_data["jti"]
    await add_to_blacklist(jti=jti)
    return JSONResponse(content={"logged_out": "Successfully"})


@router.get("/refresh")
async def get_new_token(token_data: dict = Depends(RefreshTokenBearer())):
    expiry_time = token_data["exp"]
    user_data = token_data["user"]
    present_time = datetime.now()
    if datetime.timestamp(present_time) < expiry_time:
        new_token = encode_token(user_data)
        return JSONResponse(content={"new_access_token": new_token})
    raise RefreshTokenError()
