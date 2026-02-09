import datetime

from pydantic import BaseModel, Field
from typing import Optional

from sqlalchemy import Column, Boolean


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)

class TaskRequest(BaseModel):
    content: str = Field( min_length=3, max_length=255)
    priority: int = Field()
    due_date: datetime.datetime = Field(...)

class TaskResponse(BaseModel):
    id: int = Field(...)
    content: str = Field
    username: str = Field
    priority: int = Field()
    status: bool = Field()
    created_at: datetime.datetime = Field()

class UserSharedList(BaseModel):
    email: str = Field
    id: int = Field


class UserPublic(BaseModel):
    username: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"