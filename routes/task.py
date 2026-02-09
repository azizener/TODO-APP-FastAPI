
from fastapi import Depends, APIRouter
from starlette import status
from datetime import datetime

from typing import List

from DTOs.UserDetailsAndAuth import TaskRequest, TaskResponse, UserSharedList
from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select
import models
from pydantic import parse_obj_as
from db import get_db

router = APIRouter(prefix="/task", tags=["task"])


@router.post("/add", status_code=201, summary="Create a new task")
def add_task(request: Request, body: TaskRequest, db: Session = Depends(get_db)):

    username = request.state.username
    create_task(username, body, db)
    return {"message": "task added successfully!"}

# todo requires testing for /activate endpoint
@router.post("/share/activate", status_code=200, summary="switching sharing status activation")
def activate_sharing(request: Request, db: Session = Depends(get_db)):

    username = request.state.username
    switch_activation_status(username, db)
    return {"message": "statsu switched successfully!"}

def switch_activation_status(username: str , db):
    user = db.query(models.User).filter_by(username=username).first()
    user.is_shared = False if user.is_shared == True else True

    db.commit()
    db.refresh(user)

@router.post("/share/{email}", status_code=201, summary="Create a new task")
def share_task(request: Request, email: str, db: Session = Depends(get_db)):

    username = request.state.username
    allow_user_to_view(username, email, db)
    return {"message": "task added successfully!"}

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
    if db.query(models.SharedTasks).filter(models.SharedTasks.shared_to==shared_to.id, models.SharedTasks.sharing ==sharing.id).first():
        return None
    sharing.is_shared = True
    db.commit()
    db.refresh(sharing)

    share_tasks = models.SharedTasks(shared_to=shared_to.id, sharing=sharing.id)
    db.add(share_tasks)
    db.commit()
    db.refresh(share_tasks)
    return share_tasks
# todo i am currently verifying the talker by making him enter his name, i should decode the jwt and find out who he is,
@router.get("/view/", status_code=200, summary="get all tasks from oldest first trainling the latest")
def get_task(request: Request, priority: int = 0,db: Session = Depends(get_db)) -> list[TaskResponse]:
    username = request.state.username
    return get_all_tasks(username, priority, db)


@router.get("/view/shared/tasks/{user_id}", status_code=200, summary="get all tasks from oldest first trainling the latest")
def get_shared_tasks(request: Request,user_id: int, db: Session = Depends(get_db)):
    username = request.state.username
    return show_shared_tasks(username, user_id, db)

def show_shared_tasks(username: str,user_id: int, db):
    sharing = db.query(models.User).filter(models.User.id==user_id, models.User.is_shared == True).first()

    if sharing is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="user doesn't allow sharing",
        )
    shared_to = db.query(models.User).filter_by(username=username).first()
    if db.query(models.SharedTasks).filter(models.SharedTasks.shared_to == shared_to.id, models.SharedTasks.sharing ==sharing.id).first():
        return db.query(models.Task).filter(models.Task.username == sharing.username, models.Task.deleted_at == None).all()
    return None


# todo haven't tested it yet
@router.get("/view/shared/users", status_code=200, summary="get all tasks from oldest first trainling the latest")
def get_shared_users(request: Request, db: Session = Depends(get_db)) -> list[UserSharedList]:
    username = request.state.username
    return show_shared_users(username, db)

def show_shared_users(username: str, db):
    shared_to = db.query(models.User).filter_by(username=username).first()
    return db.query(models.User).select_from(models.SharedTasks).filter(models.SharedTasks.shared_to == shared_to.id).all()
    # return db.query(models.User.email, models.User.id).select_from(models.User).join(models.SharedTasks, models.User.id == models.SharedTasks.shared_to).where(models.User.username == username, models.User.is_shared == True)


    # db.query(models.SharedTasks).filter(models.SharedTasks.shared_to)
    # return db.query(models.Task).join().filter(models.Task.username == username, models.Task.deleted_at == None).order_by(models.Task.created_at.asc()).all()



# todo remove path varrialves andm keep it params
@router.put("/modify/{id}", status_code=204,summary="get all tasks from oldest first trainling the latest")
def edit_task(id: int, body: TaskRequest,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return modify_task(username, id, body, db)

@router.put("/modify/status/{id}", status_code=204,summary="get all tasks from oldest first trainling the latest")
def trigger_status_task(id: int,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return modify_status_task(username, id, db)

@router.delete("/del/{id}", status_code=204,summary="get all tasks from oldest first trainling the latest")
def del_task(id: int,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return delete_task(username, id, db)

def modify_status_task(username: str, taskid: int , db):
    task = db.query(models.Task).filter(models.Task.username == username, models.Task.id == taskid).first()

    task.status = False if task.status == True else True
    task.updated_at = datetime.now()
    db.commit()
    db.refresh(task)

#todo it must appear in a numbered list
def get_all_tasks(username: str, priority: int, db):
    # Note in terms of priority: 1-level 1 priority, 2-level 2 priority
    match priority:
        case 1:
            return db.query(models.Task).filter(models.Task.username == username, models.Task.deleted_at == None).order_by(models.Task.priority.asc(), models.Task.created_at.asc()).all()
        case 2:
            return db.query(models.Task).filter(models.Task.username == username,models.Task.deleted_at == None).order_by(models.Task.priority.desc(),models.Task.created_at.asc()).all()
        case _:
            return db.query(models.Task).filter(models.Task.username == username, models.Task.deleted_at == None).order_by(models.Task.created_at.asc()).all()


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
    db.commit()
    db.refresh(new_task)
    return new_task