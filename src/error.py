from fastapi.requests import Request
from typing import Any, Callable
from fastapi.responses import JSONResponse
from fastapi import FastAPI, status


class BaseException(Exception):
    pass


class InvalidToken(BaseException):
    """Raised if token is invalid"""

    pass


class UserNotFound(BaseException):
    "Raised if user is not found"

    pass


class PasswordIncorrect(BaseException):
    "Raised if password is incorrect"

    pass


class ExpiredToken(BaseException):
    "Raised if token is expired"

    pass


class AccessTokenError(BaseException):
    "Raised if access token is invalid"

    pass


class RefreshTokenError(BaseException):
    "Raised if refresh token is invalid"

    pass


class AuthorizationError(BaseException):
    "Raised if user is not authorized"

    pass


class InsufficentFunds(BaseException):
    "Raised if funds are not enough"

    pass


class TransactionNotFound(BaseException):
    "Raised if transaction is not found"

    pass


class NotVerified(BaseException):
    "Raised of user is not verified"

    pass


def create_exception_handler(
    status_code, description: Any
) -> Callable[[Request, Exception], JSONResponse]:
    async def exception_handler(request: Request, exec: BaseException):
        return JSONResponse(
            content={"status_code": status_code, "description": description}
        )

    return exception_handler


def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(
        InvalidToken,
        create_exception_handler(
            status_code=403,
            description={
                "error": "Token is invalid",
                "resolution": "Please Provide a valid token".title(),
            },
        ),
    )
    app.add_exception_handler(
        UserNotFound,
        create_exception_handler(
            status_code=404,
            description={
                "error": "User not found",
                "resolution": "Check if email is correct".title(),
            },
        ),
    )
    app.add_exception_handler(
        PasswordIncorrect,
        create_exception_handler(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            description={
                "error": "Password is incorrect",
                "resolution": "Provide the right password".title(),
            },
        ),
    )
    app.add_exception_handler(
        ExpiredToken,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            description={
                "error": "Token is expired",
                "resolution": "Provide a valid token",
            },
        ),
    )
    app.add_exception_handler(
        AccessTokenError,
        create_exception_handler(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            description={
                "error": "Invalid acess token".title(),
                "resolution": "Provide a valid access token".title(),
            },
        ),
    )
    app.add_exception_handler(
        RefreshTokenError,
        create_exception_handler(
            status_code=status.HTTP_406_NOT_ACCEPTABLE,
            description={
                "error": "Invalid Refresh Token",
                "resolution": "Provide a valid Refresh Token".title(),
            },
        ),
    )
    app.add_exception_handler(
        AuthorizationError,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            description={
                "error": "Authorization required",
                "resolution": "User needs to be authorized to access".title(),
            },
        ),
    )
    app.add_exception_handler(
        InsufficentFunds,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            description={
                "error": "Funds are not enough".title(),
                "resolution": "Please check your balance".title(),
            },
        ),
    )
    app.add_exception_handler(
        TransactionNotFound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            description={
                "error": "Transaction cannot be found of this date",
                "resolution": "Confirm date of transaction",
            },
        ),
    )

    app.add_exception_handler(
        NotVerified,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            description={
                "error": "User is not verified",
                "resolution": "Please check your email for a link or request for another",
            },
        ),
    )

    @app.exception_handler(exc_class_or_status_code=500)
    async def create_exception(request: Request, exc: BaseException):
        return JSONResponse(
            content={"error": "Oops! Something went wrong server error"},
            status_code=500,
        )
