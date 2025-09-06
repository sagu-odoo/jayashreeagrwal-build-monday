from enum import Enum
from typing import List, Optional
from sqlmodel import SQLModel
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from functions.auth import get_current_user
from functions.database import Project, ProjectMemberLink, Task, get_session, User

class ProjectRole(str, Enum):
    """Represents the possible roles a user can have in a project."""
    admin = "admin"
    member = "member"

class ProjectCreate(SQLModel):
    title: str
    description: Optional[str] = None

class TaskStatus(str, Enum):
    backlog =  "Backlog"
    todo = "To_Do"
    in_progress = "In_Progress"
    in_review = "In_Review"
    done = "Done"

class TaskRead(SQLModel):
    title: str
    id: int
    description: Optional[str]
    deadline: int
    project_id: int
    assignee_user_id: int
    assigner_user_id: int
    status: str

class ProjectMemberLinkRead(SQLModel):
    id: int
    assignee_user_id: int
    assigner_user_id: int
    project_id: int

class ProjectRead(SQLModel):
    id: int
    admin_user_id: int
    tasks: List["TaskRead"] = []
    members: List["ProjectMemberLink"] = []

router = APIRouter()

# Get all the project in the platform
@router.get("/allProjects", status_code=200, response_model=List[Project], summary="Retrieve all projects")
def register_user(
    session: Session = Depends(get_session)
    ):
    """
    Retrieve all projects that the current user is a member of.
    """
    projects = session.exec(
        select(Project)
    ).all()
    
    return projects


# Get all of the users projects
@router.get("/myProjects", response_model=List[Project], summary="Retrieve all projects that the current user is a member of.")
def get_all_projects(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve all projects that the current user is a member of.
    """
    projects = session.exec(
        select(Project)
        .join(ProjectMemberLink)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).all()
    
    return projects

# Add new projects
@router.post(
    "/newProject", 
    status_code=status.HTTP_201_CREATED
)
def create_project(
    project: ProjectCreate, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new project. The current authenticated user is automatically set as the admin.
    """

    db_project = Project(
        title=project.title, 
        description=project.description, 
        admin_user_id=current_user.id
    )
    session.add(db_project)
    session.commit()
    session.refresh(db_project)

    project_link = ProjectMemberLink(
        user_id=current_user.id, 
        project_id=db_project.id, 
        role= "admin"
    )
    session.add(project_link)
    session.commit()
    session.refresh(project_link)

    return {"message": "Project created successfully", "projectId": db_project.id}

# Delete Existing Projects
@router.delete("/deleteProject/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int, 
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a project and all associated tasks and memberships.
    Requires the current user to be the project administrator.
    """
    
    project_to_delete = session.exec(
        select(Project).where(Project.id == project_id)
    ).first()

    if not project_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )
    
    if project_to_delete.admin_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this project."
        )

    tasks_to_delete = session.exec(
        select(Task).where(Task.project_id == project_id)
    ).all()
    for task in tasks_to_delete:
        session.delete(task)
    
    member_links_to_delete = session.exec(
        select(ProjectMemberLink).where(ProjectMemberLink.project_id == project_id)
    ).all()
    for link in member_links_to_delete:
        session.delete(link)

    session.delete(project_to_delete)
    
    session.commit()
    return {"message": "Project deleted successfully."}

# Get Individual Project
@router.get("/getProject/{project_id}", response_model=ProjectRead)
def get_project_by_id(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Retrieve a specific project by its ID.
    """

    project_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()

    if not project_link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or user is not a member."
        )

    project = session.exec(
        select(Project)
        .where(Project.id == project_id)
    ).first()

    tasks = session.exec(
        select(Task).where(Task.project_id == project_id)
    ).all()
    
    members = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == project_id)
    ).all()

    return ProjectRead(
        id=project.id,
        admin_user_id=project.admin_user_id,
        tasks=tasks,
        members=members
    )

# Join Project
@router.post("/projects/{project_id}/join", status_code=status.HTTP_201_CREATED)
def join_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Allows a user to join a project.
    """

    project_exists = session.exec(
        select(Project).where(Project.id == project_id)
    ).first()

    if not project_exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found."
        )

    existing_link = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()
    if existing_link:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this project."
        )

    new_link = ProjectMemberLink(
        user_id=current_user.id,
        project_id=project_id,
        role=ProjectRole.member
    )
    session.add(new_link)
    session.commit()
    session.refresh(new_link)

    return {"message": "User joined the project succesfully.", "projectId": project_id}

# Leave a project
@router.delete("/projects/{project_id}/leave", status_code=status.HTTP_204_NO_CONTENT)
def leave_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Allows a user to leave a project they are a member of.
    """

    link_to_delete = session.exec(
        select(ProjectMemberLink)
        .where(ProjectMemberLink.project_id == project_id)
        .where(ProjectMemberLink.user_id == current_user.id)
    ).first()

    if not link_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User is not a member of this project."
        )

    project = session.exec(
        select(Project).where(Project.id == project_id)
    ).first()
    if project.admin_user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project admin cannot leave the project."
        )

    session.delete(link_to_delete)
    session.commit()
    return {"message": "Successfully left the project."}
