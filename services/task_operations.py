from starlette import status

from DTOs.UserDetailsAndAuth import TaskRequest
from fastapi import HTTPException
from sqlalchemy.orm import Session
from schema import models

from datetime import datetime

from services.scheduling import scheduler

def show_shared_users(username: str, db):
    shared_to = db.query(models.User).filter_by(username=username).first()
    try:
        return db.query(models.User).select_from(models.SharedTasks).filter(
            models.SharedTasks.shared_to == shared_to.id).all()
    except:
        raise HTTPException(status_code=500, detail="Couldn't show shared users")

def switch_activation_status(username: str , db):
    user = db.query(models.User).filter_by(username=username).first()
    user.is_shared = False if user.is_shared == True else True

    db.commit()
    db.refresh(user)


def allow_user_to_view(username: str,email: str, db: Session):
    sharing = db.query(models.User).filter_by(username=username).first()
    if sharing is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="current account is not found",
    )

    shared_to = db.query(models.User).filter_by(email=email).first()
    if shared_to is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="provided email isn't registered",
    )
    try:
        if db.query(models.SharedTasks).filter(models.SharedTasks.shared_to == shared_to.id, models.SharedTasks.sharing == sharing.id).first():
            return None
        sharing.is_shared = True
        db.commit()
        db.refresh(sharing)

        share_tasks = models.SharedTasks(shared_to=shared_to.id, sharing=sharing.id)
        db.add(share_tasks)
        db.commit()
        db.refresh(share_tasks)
        return share_tasks
    except:
        raise HTTPException(status_code=500, detail="Couldn't show shared users")




def show_shared_tasks(username: str,user_id: int, db):
    sharing = db.query(models.User).filter(models.User.id == user_id, models.User.is_shared == True).first()

    if sharing is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="user doesn't allow sharing",
        )
    try:
        shared_to = db.query(models.User).filter_by(username=username).first()
        if db.query(models.SharedTasks).filter(models.SharedTasks.shared_to == shared_to.id, models.SharedTasks.sharing == sharing.id).first():
            return db.query(models.Task).filter(models.Task.username == sharing.username, models.Task.deleted_at == None).all()
        return None
    except:
        raise HTTPException(status_code=500, detail="Couldn't show shared tasks")



def modify_status_task(username: str, taskid: int , db):
    task = db.query(models.Task).filter(models.Task.username == username, models.Task.id == taskid).first()

    task.status = False if task.status == True else True
    task.updated_at = datetime.now()
    db.commit()
    db.refresh(task)

#todo it must appear in a numbered list
def get_all_tasks(username: str, priority: int, db):
    # Note in terms of priority: 1-level 1 priority, 2-level 2 priority

    try:
        match priority:
            case 1:
                return db.query(models.Task).filter(models.Task.username == username, models.Task.deleted_at == None).order_by(
                    models.Task.priority.asc(), models.Task.created_at.asc()).all()
            case 2:
                return db.query(models.Task).filter(models.Task.username == username, models.Task.deleted_at == None).order_by(
                    models.Task.priority.desc(), models.Task.created_at.asc()).all()
            case _:
                return db.query(models.Task).filter(models.Task.username == username, models.Task.deleted_at == None).order_by(
                    models.Task.created_at.asc()).all()
    except:
        raise HTTPException(status_code=500, detail="Couldn't retrive all tasks")


def modify_task(username: str, taskid: int, body: TaskRequest , db):
    task = db.query(models.Task).filter(models.Task.username == username, models.Task.id == taskid).first()

    task.content = body.content
    task.priority = body.priority
    task.status = body.status
    task.updated_at = datetime.now()
    db.commit()
    db.refresh(task)

def delete_task(username: str, taskid: int , db):
    task = db.query(models.Task).filter(models.Task.username == username, models.Task.id == taskid).first()
    task.deleted_at =datetime.now().astimezone()
    db.commit()
    db.refresh(task)

def create_task(username: str,body:TaskRequest, db: Session):
    new_task = models.Task(content=body.content, username=username, priority=body.priority, status=True, due_date=body.due_date)
    db.add(new_task)
    scheduler(new_task.due_date, new_task.id)
    db.commit()
    db.refresh(new_task)
    return new_task