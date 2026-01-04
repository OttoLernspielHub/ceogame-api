from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
import bcrypt
from database import get_session
from models import User

# OAuth2 scheme definition
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_password_hash(password: str) -> str:
    """
    Generates a bcrypt hash for a given password.

    Args:
        password (str): The plain text password.

    Returns:
        str: The hashed password as a UTF-8 string.
    """
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(pwd_bytes, salt)
    return hashed_bytes.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain password against a stored hash.

    Args:
        plain_password (str): The plain text password input by the user.
        hashed_password (str): The bcrypt hash stored in the database.

    Returns:
        bool: True if passwords match, False otherwise.
    """
    password_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)

def get_current_user(
    token: str = Depends(oauth2_scheme), 
    session: Session = Depends(get_session)
) -> User:
    """
    Dependency to retrieve the current user based on the provided token.

    Args:
        token (str): The authentication token (currently the username).
        session (Session): The database session.

    Raises:
        HTTPException: If the user cannot be found or token is invalid.

    Returns:
        User: The database user object corresponding to the token.
    """
    # Logic preserved: Token is treated as the username
    user = session.exec(select(User).where(User.username == token)).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials", # Translated to English
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user