from sqlalchemy import Column, Integer, String, DateTime, func, Boolean
from db import Base

# todo depenedy join via username with users table
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(String(250), nullable=False)
    username = Column(String(100), index=True, nullable=False)
    priority = Column(Integer, nullable=False)
    status = Column(Boolean, nullable=False)
    due_date = Column(DateTime(timezone=True))
    deleted_at = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100),unique=True,  nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(100), nullable=False)
    is_shared = Column(Boolean)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SharedTasks(Base):
    __tablename__ = "shared_tasks"

    id = Column(Integer, primary_key=True, index=True)
    sharing = Column(Integer, nullable=False)
    shared_to = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())