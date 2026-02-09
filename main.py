import time
from fastapi import FastAPI, HTTPException, Request, Depends
from sqlalchemy.orm import Session

from db import Base, engine, get_db
from security.jwtHelpers import get_current_user
from routes import users, task
from fastapi import FastAPI

Base.metadata.create_all(bind=engine)


app = FastAPI(title="TODO Application private routes")

app.include_router(users.router)

app.include_router(task.router)



@app.middleware("http")
async def security_filter_check(request: Request, call_next):
    print("request details:", request.url.path)
    if request.url.path.__contains__("/auth")is False:
        print("INSIDE THE REQUEST COMTAINS:", request.url.path)
        if request.headers.get("Authorization") is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        username = await get_current_user(request.headers.get("Authorization").removeprefix("Bearer "))
        # request.headers.keys("username", username)
        request.state.username = username
        print("dawdawda", request.headers.__dict__)

    print("Processing request")
    start_time = time.perf_counter()
    process_time = time.perf_counter() - start_time
    print("time took to process", process_time)
    response = await call_next(request)
    return response