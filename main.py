import time

from fastapi import HTTPException, Request

from config.db import Base, engine
from security.jwtHelpers import get_current_user
from routes import users, task
from fastapi import FastAPI
import logging
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TODO Application private routes")

logger = logging.getLogger('uvicorn.error')

logger.info('API is starting up')
app.include_router(users.router)

app.include_router(task.router)

@app.middleware("http")
async def security_filter_check(request: Request, call_next):
    logger.info("request details:", request.url.path)
    if request.url.path.__contains__("/auth")is False:
        if request.headers.get("Authorization") is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        username = await get_current_user(request.headers.get("Authorization").removeprefix("Bearer "))
        request.state.username = username

    logger.info("Processing request")

    start_time = time.perf_counter()
    process_time = time.perf_counter() - start_time
    logger.info("time took to process", process_time)
    response = await call_next(request)
    return response