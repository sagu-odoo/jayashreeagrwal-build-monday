from typing import List, Optional
from enum import Enum as EnumPydantic
from sqlmodel import Relationship, SQLModel, Field, Session, create_engine
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DATABASE_URL = "sqlite:///database.db"

engine = create_engine(DATABASE_URL)

class ProjectMemberLink(SQLModel, table=True):
    user_id: Optional[int] = Field(
        default=None, foreign_key="user.id", primary_key=True
    )
    project_id: Optional[int] = Field(
        default=None, foreign_key="project.id", primary_key=True
    )
    role: str = "member"

class User(SQLModel, table=True):
    """Database model for a user."""
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, min_length=3, max_length=50)
    hashed_password: str
    visibleUsername: str = Field(description="The name of the user")

    projects_as_admin: List["Project"] = Relationship(
        back_populates="admin_user",
        sa_relationship_kwargs={"foreign_keys": "Project.admin_user_id"}
    )
    assigned_tasks: List["Task"] = Relationship(
        back_populates="assignee_user",
        sa_relationship_kwargs={"foreign_keys": "Task.assignee_user_id"}
    )
    assigned_by_tasks: List["Task"] = Relationship(
        back_populates="assigner_user",
        sa_relationship_kwargs={"foreign_keys": "Task.assigner_user_id"}
    )
    projects: List["Project"] = Relationship(
        back_populates="members", link_model=ProjectMemberLink
    )

class Project(SQLModel, table=True):
    """Database model for a project."""
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    admin_user_id: int = Field(foreign_key="user.id")

    admin_user: User = Relationship(back_populates="projects_as_admin")
    tasks: List["Task"] = Relationship(back_populates="project")
    members: List["User"] = Relationship(
        back_populates="projects", link_model=ProjectMemberLink
    )

class TaskStatus(str, EnumPydantic):
    """Represents the possible statuses for a task."""
    backlog =  "Backlog"
    todo = "To_Do"
    in_progress = "In_Progress"
    in_review = "In_Review"
    done = "Done"

class Task(SQLModel, table=True):
    """Database model for a task."""
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    deadline: int
    status: TaskStatus = "open"

    project_id: int = Field(foreign_key="project.id")
    project: Project = Relationship(back_populates="tasks")
    assignee_user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    assigner_user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    assignee_user: User = Relationship(
        back_populates="assigned_tasks",
        sa_relationship_kwargs={"foreign_keys": "Task.assignee_user_id"}
    )
    assigner_user: User = Relationship(
        back_populates="assigned_by_tasks",
        sa_relationship_kwargs={"foreign_keys": "Task.assigner_user_id"}
    )



def create_db_and_tables():
    """Creates the database and all tables defined in the models."""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Dependency function to get a database session."""
    with Session(engine) as session:
        yield session
