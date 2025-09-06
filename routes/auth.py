from typing import List
from sqlmodel import SQLModel
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from functions.database import get_session, User
from functions.auth import get_current_user, hash_password, verify_password

class UserCreate(SQLModel):
    """Pydantic model for creating a new user."""
    username: str
    visibleUsername: str
    password: str

class UserLogin(SQLModel):
    """Pydantic model for user login."""
    username: str
    password: str
    

router = APIRouter()

@router.post("/join", status_code=200, summary="Register A New User")
def register_user(user_data: UserCreate,  session: Session = Depends(get_session)):
    """
    Registers a new user by hashing their password and storing it in the database.
    """
    
    existing_user = session.exec(select(User).where(User.username == user_data.username)).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="Username already exists")

    hashed_password = hash_password(user_data.password)
    new_user = User(username=user_data.username, hashed_password=hashed_password, visibleUsername=user_data.visibleUsername)

    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    return {"message": "User registered successfully", "user_id": new_user.id}


@router.post("/login", summary="Login with username and password")
def login_user(user_data: UserLogin, session: Session = Depends(get_session)):
    """
    Logs in a user by verifying their password against the stored hashed password.
    """
    user = session.exec(select(User).where(User.username == user_data.username)).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    return {"message": "Login successful", "username": user.username, "userId": user.id}


@router.get("/getAllMemebers", status_code=200, summary="All the members of the platform", response_model=List[User])
def register_user(current_user: User = Depends(get_current_user),  session: Session = Depends(get_session)):
    """
    All the members of the platform
    """
    
    existing_user = session.exec(select(User).where(User.id == current_user.id)).first()
    if not existing_user:
        raise HTTPException(status_code=409, detail="Invalid User")

    allTheUsers = session.exec(select(User)).all()
    
    return allTheUsers