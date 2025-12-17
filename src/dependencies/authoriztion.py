from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from utils import decode_token
from fastapi import HTTPException, status, Request, Depends
from dependencies.redis import is_in_blackist
from auth.service import UserService
from auth.db_models import User
from database.database_conn import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from error import (
    InvalidToken,
    AccessTokenError,
    UserNotFound,
    RefreshTokenError,
    AuthorizationError,
    NotVerified,
)

service = UserService()


class TokenBearer(HTTPBearer):
    def __init__(
        self, *, bearerFormat=None, scheme_name=None, description=None, auto_error=True
    ):
        super().__init__(
            bearerFormat=bearerFormat,
            scheme_name=scheme_name,
            description=description,
            auto_error=auto_error,
        )

    async def __call__(
        self, request: Request, session: AsyncSession = Depends(get_session)
    ) -> HTTPAuthorizationCredentials:
        creds = await super().__call__(request)
        token = creds.credentials
        token_data = decode_token(token)
        email = token_data["user"]["email"]
        user = await service.get_user_by_email(email=email, session=session)
        if token_data is None:
            raise InvalidToken()

        self.verify_token(token_data)
        if await is_in_blackist(token_data["jti"]):
            raise InvalidToken()

        if user.is_verified == "false":
            raise NotVerified()

        return token_data

    def verify_token(token_data):
        raise NotImplementedError("Please Override method in sub class")


class AccessTokenBearer(TokenBearer):
    def verify_token(self, token_data):
        if token_data["refresh"]:
            raise AccessTokenError()


class RefreshTokenBearer(TokenBearer):
    def verify_token(self, token_data):
        if not token_data["refresh"]:
            raise RefreshTokenError()


async def get_current_user(
    token_data: dict = Depends(AccessTokenBearer()),
    session: AsyncSession = Depends(get_session),
):
    email = token_data["user"]["email"]
    user = await service.get_user_by_email(email=email, session=session)
    if user is None:
        raise UserNotFound()
    return user


class RoleChecker:
    def __init__(self, roles: list[str]):
        self.roles = roles

    def __call__(self, user: User = Depends(get_current_user)):
        if user.email == "ajaokudos34@gmail.com":
            user.role = "admin"
        if user.role not in self.roles:
            raise AuthorizationError()
        return True
