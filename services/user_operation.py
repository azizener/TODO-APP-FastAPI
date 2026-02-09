from fastapi import HTTPException
from sqlalchemy.orm import Session

from schema import models
from security.jwtHelpers import verify_password, get_user


def authenticate_user(username: str, password: str, db: Session):
    user = get_user(username, db)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user



def create_user(username: str,email: str, hashed_password: str, db: Session):
    if db.query(models.User).filter(models.User.username == username, models.User.email == email).first() is not None:
        raise HTTPException(status_code=409, detail="Username/Email already registered")
    new_user = models.User(username=username, email=email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

