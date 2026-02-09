
from fastapi import Depends, APIRouter
from fastapi.security import  OAuth2PasswordRequestForm
from security.jwtHelpers import hash_password, authenticate_user, create_access_token
from DTOs.UserDetailsAndAuth import UserCreate, Token
from fastapi import HTTPException
from sqlalchemy.orm import Session
import models
from db import get_db
router = APIRouter(prefix="/auth", tags=["users"])

@router.post("/register", status_code=201, summary="Create a new user")
def register_user(body: UserCreate, db: Session = Depends(get_db)):
    hashed = hash_password(body.password)
    create_user(body.username,body.email, hashed, db)
    return {"message": "User registered successfully"}

@router.post("/login", response_model=Token)
async def login(body: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(body.username, body.password, db)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = create_access_token({"username": user.username})
    return {"access_token": access_token, "token_type": "bearer"}



def create_user(username: str,email: str, hashed_password: str, db: Session):
    new_user = models.User(username=username, email=email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

