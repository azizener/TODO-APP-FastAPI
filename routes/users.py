
from fastapi import Depends, APIRouter
from fastapi.security import  OAuth2PasswordRequestForm
from security.jwtHelpers import hash_password, create_access_token
from DTOs.UserDetailsAndAuth import UserCreate, Token
from fastapi import HTTPException
from sqlalchemy.orm import Session
from config.db import get_db
from services.user_operation import create_user, authenticate_user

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


