from enum import Enum
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import SQLModel, Session, select
from functions.auth import get_current_user
from functions.database import ProjectMemberLink, Task, get_session, User

router = APIRouter()

class TaskStatus(str, Enum):
    backlog =  "Backlog"
    todo = "To_Do"
    in_progress = "In_Progress"
    in_review = "In_Review"
    done = "Done"

class TaskCreate(SQLModel):
    title: str
    description: Optional[str]
    deadline: int
    project_id: int
    assignee_user_id: int

class TaskRead(TaskCreate):
    id: int
    assigner_user_id: int
    status: TaskStatus

class TaskUpdate(SQLModel):
    deadline: int
    status: TaskStatus

# Create Task
@router.post(
    "/createTask",
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Create a new task for a project.
    Only a project member can create a task.
    """
    
    currentUser_project_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == task.project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()

    assignee_project_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == task.project_id)
        .where(ProjectMemberLink.user_id == task.assignee_user_id)
    ).first()

    if not currentUser_project_link or not assignee_project_link:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to create a task for this project.",
        )

    db_task = Task(
        title=task.title,
        description=task.description,
        deadline=task.deadline,
        status=TaskStatus.backlog,
        project_id=task.project_id,
        assigner_user_id=current_user.id,
        assignee_user_id=task.assignee_user_id,
    )

    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

# Get Tasks
@router.get("/getTasks/{project_id}", response_model=List[TaskRead])
def get_all_tasks(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Retrieve all tasks for a specific project.
    """
    
    project_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()

    if not project_link:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this project.",
        )

    tasks = session.exec(
        select(Task).where(Task.project_id == project_id)
    ).all()
    return tasks

# Update Task
@router.patch("/updateTask/{task_id}", response_model=TaskRead)
def update_task_status_or_deadline(
    task_id: int,
    task_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Update the status or deadline of a task.
    """
    
    db_task = session.exec(
        select(Task).where(Task.id == task_id)
    ).first()

    if not db_task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found.",
        )

    project_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == db_task.project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()

    if not project_link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not authorized to update the tasks",
        )

    task_data = task_update.model_dump(exclude_unset=True)
    db_task.sqlmodel_update(task_data)
    
    session.add(db_task)
    session.commit()
    session.refresh(db_task)

    return db_task