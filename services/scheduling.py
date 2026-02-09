from fastapi import Depends
from sqlalchemy.orm import Session

from schema import models
from config.db import get_db
import asyncio
import logging

from datetime import datetime
logger = logging.getLogger('uvicorn.error')

async def scheduler(run: datetime, task_id: int, db: Session = Depends(get_db)):
    logger.info("Processing task", task_id, "in the scheduler")

    delay = (run - datetime.now()).total_seconds()
    delay = max(0, delay)
    await asyncio.sleep(delay)
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    task.status = False
    db.commit()
    db.refresh(task)
    logger.info("task: ", task.id, "status been updated successfully!")
    up_coming_task = db.query(models.Task).order_by(models.Task.due_date.asc()).first()
    if up_coming_task:
        logger.info("founder another near task", up_coming_task.id)
        scheduler(up_coming_task.due_date, up_coming_task.id, db)