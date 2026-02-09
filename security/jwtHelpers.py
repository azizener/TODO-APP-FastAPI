from typing import Optional

import jwt, jwt.exceptions
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
import logging

from schema import models
import os
from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer

logger = logging.getLogger('uvicorn.error')

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY", "SECRET")
ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30)
ALGORITHM = os.getenv("ALGORITHM","HS256")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict, expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    to_encode = data.copy()
    logger.info("creating access token")
    expire = datetime.now(timezone.utc) + timedelta(minutes=int(expires_minutes))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_user(username: str ,db: Session):
    user = db.query(models.User).filter_by(username=username).first()
    if not user:
        return None
    return user

async def get_current_user(token: str = Depends(oauth2_scheme)):
    logger.info("Processing get_current_user")

    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: Optional[str] = payload.get("username")
        logger.info("finished decoding with signture key")

        if username is None:
            raise cred_exc
    except:
        raise cred_exc
    if not username:
        raise cred_exc
    logger.info("user is authenticated")
    return username