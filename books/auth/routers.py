from books.auth.dependencies import AccessTokenBearer
from datetime import timedelta, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, status, BackgroundTasks
from .schemas import UserCreateModel, UserModel, UserLoginModel, UserBookModel, EmailModel, PasswordResetRequestModel, PasswordResetModel
from .service import UserService
from ..db.main import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.exceptions import HTTPException
from .utils import create_access_token, decode_token, verify_password, create_url_safe_token, decode_url_safe_token, get_password_hash
from fastapi.responses import JSONResponse
from .dependencies import RefreshTokenBearer, get_current_user, RoleChecker
from ..db.redis import add_jti_to_blocklist
from ..db.models import User
from ..errors import UserAlreadyExist, UserNotFound, InvalidCredentials, InvalidToken
from ..mail import mail, create_message
# from ..celery_tasks import send_email

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)
user_service = UserService()
role_checker = RoleChecker(["admin", "user"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def create_user_account(user_data: UserCreateModel, bg_tasks: BackgroundTasks, session: Annotated[AsyncSession, Depends(get_session)]):
    email = user_data.email

    user_exist = await user_service.user_exists(email, session)
    if user_exist:
        # raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User with this EMAIL already exists")
        raise UserAlreadyExist()

    new_user = await user_service.create_user(user_data, session)

    token = create_url_safe_token({"email":email})

    html_message = f"""
    <h1 style='color:red;background-color:green;'>Confirm Your Email Address</h1>
    <p>Click the link below to confirm your email address:</p>
    <a href="http://localhost:8000/auth/verify_email/{token}">Verify Email</a>
    """


    # *Same logic, but slow if we have many users registering
    # *Cuse it works without any background task
    message = create_message(
        recipients=[email],
        subject="Email Verification",
        body=html_message
    )

    # await mail.send_message(message)    without bagground tasks
    bg_tasks.add_task(mail.send_message,message)

    # emails = [email]
    # subject = "Email Verification"
    
    # send_email.delay(emails, subject, html_message)

    return {
        "message": "Check your email to verify your account",
        "user": new_user
    }

@router.post("/login")
async def login_users(login_data: UserLoginModel, session: Annotated[AsyncSession, Depends(get_session)]):
    email = login_data.email
    password = login_data.password

    user = await user_service.get_user_by_email(email, session)

    if user:
        password_valid = verify_password(password, user.password_hashed)

        if password_valid:
            access_token = create_access_token(
                user_data = {
                    "email": user.email,
                    "user_uid": str(user.uid),
                    "role": user.role
                }
            )

            refresh_token = create_access_token(
                user_data = {
                    "email": user.email,
                    "user_uid": str(user.uid)
                },
                refresh=True,
                expiry=timedelta(days=2)
            )

            return JSONResponse(
                content={
                    "message": "Login successful!",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user": {
                        "email": user.email,
                        "user_uid": str(user.uid)
                    }
                }
            )
        else:
            # raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
            raise InvalidCredentials()
    else:
        # raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        raise InvalidCredentials()

@router.post("/refresh_token")
async def get_new_access_token(token_details: Annotated[dict, Depends(RefreshTokenBearer())]):
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(
            user_data=token_details["user"]
        )

        return JSONResponse(
            content={
                "access_token": new_access_token
            }
        )
    # raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired refresh token")
    raise InvalidToken()

@router.get("/me", response_model=UserBookModel)
async def get_this_user(
    user: Annotated[User, Depends(get_current_user)],
    _: Annotated[bool, Depends(role_checker)]
):
    return user

@router.get("/logout")
async def revoke_token(
    token_details: Annotated[dict, Depends(AccessTokenBearer())],
):
    token_jti = token_details["jti"]
    await add_jti_to_blocklist(token_jti)
    return JSONResponse(
        content={
            "message": "Loged out successfully"
        },
        status_code=status.HTTP_200_OK
    )

@router.post("/send_mail")
async def send_mail(emails: EmailModel, bg_tasks: BackgroundTasks): 
    emails = emails.addresses

    html = "<h1 style='color:red'>Welcome to The Paradise of Books</h1>"

    # *the code below works, but witout background tasks, what is not good, 
    # *cause it blocks the main thread until the email is sent
    # * which is slow
    message = create_message(
        recipients=emails,
        subject="Welcome",
        body=html
    )
    # await mail.send_message(message)
    bg_tasks.add_task(mail.send_message,message)

    # send_email.delay(emails, "Welcome to The Paradise of Books", html)

    return JSONResponse(
        content={
            "message": "Mail sent successfully"
        }
    )


@router.get("/verify_email/{token}")
async def verify_user_account(token: str, session: Annotated[AsyncSession, Depends(get_session)]):
    token_data = decode_url_safe_token(token)
    if not token_data:
        raise InvalidToken()
    
    user_email = token_data.get("email")
    if user_email:
        user = await user_service.get_user_by_email(user_email, session)
        if not user:
            raise UserNotFound() 
        
        await user_service.update_user(user, {"is_verified": True}, session)
        return JSONResponse(
            content={
                "message": "User verified successfully"
            }, 
            status_code=status.HTTP_200_OK
        )
    return JSONResponse(
        content={
            "message": "Error occured during verification"
        },
        status_code=status.HTTP_400_BAD_REQUEST
    )


@router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel, session: Annotated[AsyncSession, Depends(get_session)]):
    email = email_data.email

    token = create_url_safe_token({"email":email})

    html_message = f"""
    <h1 style='color:red;background-color:green;'>Reset Your Password</h1>
    <p>Click the link below to reset your password:</p>
    <a href="http://localhost:8000/auth/password-reset-confirm/{token}">Reset Password</a>
    """

    message = create_message(
        recipients=[email],
        subject="Password Reset",
        body=html_message
    )

    await mail.send_message(message)
    return JSONResponse(
        content={
            "message": "Check your email to reset your password"
        },
        status_code=status.HTTP_200_OK
    )

@router.post("/password-reset-confirm/{token}")
async def reset_account_password(token: str, passwords: PasswordResetModel, session: Annotated[AsyncSession, Depends(get_session)]):

    if passwords.new_password != passwords.confirm_new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )


    token_data = decode_url_safe_token(token)
    if not token_data:
        raise InvalidToken()
    
    user_email = token_data.get("email")
    if user_email:
        user = await user_service.get_user_by_email(user_email, session)
        if not user:
            raise UserNotFound() 
        
        await user_service.update_user(user, {"password_hashed": get_password_hash(passwords.new_password)}, session)
        return JSONResponse(
            content={
                "message": "Password reset successfully"
            }, 
            status_code=status.HTTP_200_OK
        )
    return JSONResponse(
        content={
            "message": "Error occured during Reset"
        },
        status_code=status.HTTP_400_BAD_REQUEST
    )


@router.delete("/delete_account")
async def delete_this_user(user: Annotated[User, Depends(get_current_user)], session: Annotated[AsyncSession, Depends(get_session)]):
    result = await user_service.delete_user(user, session)
    if result:
        return JSONResponse(
            content={
                "message": "Account deleted successfully"
            },
            status_code=status.HTTP_200_OK
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error occured during deletion"
        )
