from fastapi import HTTPException, Depends
from typing import Annotated
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Request, status
from .utils import decode_token
from ..db.redis import token_in_blocklist
from ..db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .service import UserService
from ..db.models import User
from ..errors import (
    InvalidToken,
    RevokedToken,
    AccessTokenRequired,
    RefreshTokenRequired,
    UserAlreadyExist,
    InsufficientPermission,
    BookNotFound,
    AccountNotVerified
)

user_service = UserService()

class TokenBearer(HTTPBearer):
    
    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)
    
    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        
        creds = await super().__call__(request)
        token = creds.credentials
        token_data = decode_token(token)
        if not self.token_valid(token):
            # raise HTTPException(
            #     status_code=status.HTTP_403_FORBIDDEN,
            #     detail="Invalid or Expired Token"
            # )
            raise InvalidToken("Invalid or Expired Token")

        if await token_in_blocklist(token_data["jti"]):
            # raise HTTPException(
            #     status_code=status.HTTP_403_FORBIDDEN,
            #     detail={
            #         "error": "error: This token is invalid or has benn revoked", 
            #         "resolution": "Please get new token"
            #     }
            # )
            raise InvalidToken("This token is invalid or has benn revoked")

        self.verify_token_data(token_data)

        return token_data
    
    def token_valid(self, token:str) -> bool:
        token_data = decode_token(token)

        return True if token_data else False
    
    def verify_token_data(self, token_data):
        raise NotImplementedError("Please override thsi method in child classes")
    
        
class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and  token_data["refresh"]:
            # raise HTTPException(
            #     status_code=status.HTTP_403_FORBIDDEN,
            #     detail="Provide Access Token"
            # )
            raise AccessTokenRequired()

class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            # raise HTTPException(
            #     status_code=status.HTTP_403_FORBIDDEN,
            #     detail="Provide a valid refresh Token"
            # )
            raise RefreshTokenRequired()


async def get_current_user(token_details: Annotated[dict, Depends(AccessTokenBearer())],
    session: Annotated[AsyncSession, Depends(get_session)]
):
    user_email = token_details["user"]["email"]

    user = await user_service.get_user_by_email(user_email, session)

    return user

class RoleChecker:
    def __init__(self, allowed_roles: list[str]) -> None:

        self.allowed_roles = allowed_roles

    def __call__(self, current_user: Annotated[User, Depends(get_current_user)]) -> None:
        
        if not current_user.is_verified:
            raise AccountNotVerified()

        if current_user.role in self.allowed_roles:
            return True
        # raise HTTPException(
        #     status_code=status.HTTP_403_FORBIDDEN,
        #     detail="Access Denied"
        # )
        raise InsufficientPermission()