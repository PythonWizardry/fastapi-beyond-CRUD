from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from typing import Callable

class BooklyException(Exception):
    pass

class InvalidToken(BooklyException):
    pass

class RevokedToken(BooklyException):
    pass

class AccessTokenRequired(BooklyException):
    pass

class RefreshTokenRequired(BooklyException):
    pass

class UserAlreadyExist(BooklyException):
    pass

class InvalidCredentials(BooklyException):
    pass

class UserNotFound(BooklyException):
    pass

class InsufficientPermission(BooklyException):
    pass

class BookNotFound(BooklyException):
    pass

class AccountNotVerified(BooklyException):
    pass

def create_exception_handler(status_code: int, initial_detail: any) -> Callable[[Request, Exception], JSONResponse]:

    async def exeption_handler(request: Request, exc: BooklyException) -> JSONResponse:
        return JSONResponse(
            status_code=status_code,
            content={"detail": initial_detail}
        )
    return exeption_handler


def register_all_errors(app: FastAPI):
    app.add_exception_handler(
        UserAlreadyExist,
        create_exception_handler(
            status_code=400,
            initial_detail={
                "message": "User with this email already exists",
                "error_code": "user_already_exists"
            }
        )
    )

    app.add_exception_handler(
        InvalidCredentials,
        create_exception_handler(
            status_code=401,
            initial_detail={
                "message": "Invalid email or password",
                "error_code": "invalid_credentials"
            }
        )
    )
    
    app.add_exception_handler(
        UserNotFound,
        create_exception_handler(
            status_code=404,
            initial_detail={
                "message": "User not found",
                "error_code": "user_not_found"
            }
        )
    )
    
    app.add_exception_handler(
        InsufficientPermission,
        create_exception_handler(
            status_code=403,
            initial_detail={
                "message": "You do not have enough permissions to perform this action",
                "error_code": "insufficient_permission"
            }
        )
    )
    
    app.add_exception_handler(
        BookNotFound,
        create_exception_handler(
            status_code=404,
            initial_detail={
                "message": "Book not found",
                "error_code": "book_not_found"
            }
        )
    )
    
    app.add_exception_handler(
        AccessTokenRequired,
        create_exception_handler(
            status_code=401,
            initial_detail={
                "message": "Please provide a valid access token",
                "error_code": "access_token_required"
            }
        )
    )
    
    app.add_exception_handler(
        RefreshTokenRequired,
        create_exception_handler(
            status_code=401,
            initial_detail={
                "message": "Please provide a valid refresh token",
                "error_code": "refresh_token_required"
            }
        )
    )
    
    app.add_exception_handler(
        RevokedToken,
        create_exception_handler(
            status_code=401,
            initial_detail={
                "message": "This token has been revoked. Please log in again",
                "error_code": "token_revoked"
            }
        )
    )

    app.add_exception_handler(
        InvalidToken,
        create_exception_handler(
            status_code=403,
            initial_detail={
                "message": "Invalid or expired token",
                "error_code": "invalid_token"
            }
        )
    )
    app.add_exception_handler(
        AccountNotVerified,
        create_exception_handler(
            status_code=403,
            initial_detail={
                "message": "Account not verified",
                "error_code": "account_not_verified",
                "resolution": "Please verify your email to continue"
            }
        )
    )

    @app.exception_handler(500)
    async def internal_server_error(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "message": "Internal server error",
                "error_code": "internal_server_error"
            }
        )
        
