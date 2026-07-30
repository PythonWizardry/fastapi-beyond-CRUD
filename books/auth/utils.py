import logging
from uuid import uuid4
import uuid
from datetime import timedelta, datetime
from pwdlib import PasswordHash
import jwt
from ..config import settings
import uuid
import logging
from itsdangerous import URLSafeTimedSerializer

password_hash = PasswordHash.recommended()

ACCESS_TOKEN_EXPIRE = 30

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password)


def create_access_token(user_data: dict, expiry: timedelta = None, refresh: bool = False):
    payload = {}
    payload.update({
        "user": user_data,
    })
    payload["exp"] = datetime.now() + (expiry if expiry else timedelta(minutes=ACCESS_TOKEN_EXPIRE))
    payload["jti"] = str(uuid.uuid4())

    payload["refresh"] = refresh
    token = jwt.encode(
        payload=payload,
        key=settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )
    return token

def decode_token(token: str) -> dict:
    try:
        token_data = jwt.decode(
            jwt=token,
            key=settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return token_data
    except jwt.PyJWKError as e:
        logging.exception(e)
        return None


serializer = URLSafeTimedSerializer(
    secret_key=settings.JWT_SECRET,
    salt="email-verification"
)

def create_url_safe_token(data: dict):
    token = serializer.dumps(data)
    return token

def decode_url_safe_token(token: str):
    try:
        token_data = serializer.loads(token)
        return token_data
    except Exception as e:
        logging.error(str(e))
