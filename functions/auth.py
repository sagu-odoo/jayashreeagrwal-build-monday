import json
from fastapi import HTTPException, Header
from passlib.context import CryptContext
from functions.database import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_current_user(authorization: str = Header(..., description="The JWT token from the frontend")):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid or missing token.")

    jsonRequestBody = authorization.split(" ")
    try:
        userProfile = json.loads(jsonRequestBody[1])
        return User(id=userProfile["id"], username=userProfile["username"], hashed_password="hashed_password")
    except Exception as e :
        raise HTTPException(status_code=401, detail="Invalid User Data")

def hash_password(password: str) -> str:
    """Hashes a plain-text password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a stored hashed password."""
    return pwd_context.verify(plain_password, hashed_password)

