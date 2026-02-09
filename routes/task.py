
from fastapi import Depends, APIRouter

from DTOs.UserDetailsAndAuth import TaskRequest, TaskResponse, UserSharedList
from fastapi import Request
from sqlalchemy.orm import Session
from config.db import get_db
from services.task_operations import create_task, switch_activation_status, allow_user_to_view, get_all_tasks, \
    show_shared_tasks, modify_status_task, delete_task, modify_task, show_shared_users

router = APIRouter(prefix="/task", tags=["task"])
@router.post("/add", status_code=201, summary="Create a new task")
def add_task(request: Request, body: TaskRequest, db: Session = Depends(get_db)):

    username = request.state.username
    create_task(username, body, db)
    return {"message": "task added successfully!"}
@router.post("/share/activate", status_code=200, summary="switching sharing status activation")
def activate_sharing(request: Request, db: Session = Depends(get_db)):

    username = request.state.username
    switch_activation_status(username, db)
    return {"message": "status switched successfully!"}

@router.post("/share/{email}", status_code=201, summary="Create a new task sharer")
def share_task(request: Request, email: str, db: Session = Depends(get_db)):

    username = request.state.username
    allow_user_to_view(username, email, db)
    return {"message": "The other person can view your tasks successfully!"}

@router.get("/view/", status_code=200, summary="View all active tasks")
def get_task(request: Request, priority: int = 0,db: Session = Depends(get_db)) -> list[TaskResponse]:
    username = request.state.username
    return get_all_tasks(username, priority, db)

@router.get("/view/shared/tasks/{user_id}", status_code=200, summary="View shared tasks")
def get_shared_tasks(request: Request,user_id: int, db: Session = Depends(get_db)):
    username = request.state.username
    return show_shared_tasks(username, user_id, db)

@router.get("/view/shared/users", status_code=200, summary="Show all users who shared tasks with you")
def get_shared_users(request: Request, db: Session = Depends(get_db)) -> list[UserSharedList]:
    username = request.state.username
    return show_shared_users(username, db)

@router.put("/modify/{id}", status_code=204,summary="Modify the active tasks")
def edit_task(id: int, body: TaskRequest,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return modify_task(username, id, body, db)

@router.put("/modify/status/{id}", status_code=204,summary="Switch task status")
def trigger_status_task(id: int,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return modify_status_task(username, id, db)

@router.delete("/del/{id}", status_code=204,summary="delete tasks")
def del_task(id: int,request: Request ,db: Session = Depends(get_db)):
    username = request.state.username
    return delete_task(username, id, db)