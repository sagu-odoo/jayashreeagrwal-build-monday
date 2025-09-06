from passlib.context import CryptContext
from functions.database import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# TODO: CURRENT USER IMPLIMENTATION
def get_current_user():
    return User(id=1, username="test_user", hashed_password="hashed_password")

def hash_password(password: str) -> str:
    """Hashes a plain-text password."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a stored hashed password."""
    return pwd_context.verify(plain_password, hashed_password)

