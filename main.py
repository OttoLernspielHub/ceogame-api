import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from art import tprint
import os
from dotenv import load_dotenv

# Import own files
from database import create_db_and_tables, get_session
from models import User, SchoolClass
from security import get_password_hash, verify_password, get_current_user
from schemas import UserCreate, LoginSchema, CoinSchema
from defaults import create_default_users

# --- CONFIGURATION ---
# Configure logger
logger = logging.getLogger("uvicorn")

# Load default values from .env file if it exists - fallback to .env_example - must be done before the import of the
if not load_dotenv(".env"):
    logger.info("No .env file found. Loading .env_example as Fallback.")
    logger.warning(
        "This is not recommended in productive operation! You should rename the file .env_example to .env and set your own values for the variables!"
    )
    load_dotenv(".env_example")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for the FastAPI application.
    Handles startup and shutdown events.
    """
    # --- STARTUP LOGIC ---
    tprint("CEOGame")
    create_db_and_tables()
    logger.info("Database initialized!")
    create_default_users()
    logger.info("Configured endpoints to be allowed for CORS:")
    for origin in origins:
        logger.info(origin)
        
    yield  # Application runs here

    # --- SHUTDOWN LOGIC ---
    logger.info("Stopping app.")


app = FastAPI(lifespan=lifespan)

# --- CORS Configuration ---
origins = os.getenv("ALLOWED_HOSTS").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API ENDPOINTS ---


@app.post("/register")
def register(user_data: UserCreate, session: Session = Depends(get_session)):
    """
    Registers a new user in the system.

    Args:
        user_data (UserCreate): The user registration data.
        session (Session): Database session dependency.

    Raises:
        HTTPException: If the username is already taken.

    Returns:
        dict: Success message.
    """
    # Check if user already exists
    existing_user = session.exec(
        select(User).where(User.username == user_data.username)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed_pw = get_password_hash(user_data.password)

    # Create User model instance
    user = User(
        username=user_data.username,
        hashed_password=hashed_pw,
        class_id=user_data.class_id,
        coins=user_data.coins,
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    logger.info(f"New user registered: {user.username}")
    return {"message": "User successfully created"}


@app.post("/token")
def login(login_data: LoginSchema, session: Session = Depends(get_session)):
    """
    Authenticates a user and returns an access token.

    Args:
        login_data (LoginSchema): Credentials (username and password).
        session (Session): Database session dependency.

    Raises:
        HTTPException: If credentials are invalid.

    Returns:
        dict: JSON containing the access token and token type.
    """
    user = session.exec(
        select(User).where(User.username == login_data.username)
    ).first()

    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=400, detail="User does not exist or invalid password"
        )

    # Logic preserved: Returning username as token
    return {"access_token": user.username, "token_type": "bearer"}


@app.get("/score")
def get_score(username: str, session: Session = Depends(get_session)):
    """
    Retrieves the coin score for a specific user.

    Args:
        username (str): The username to query.
        session (Session): Database session dependency.

    Returns:
        int: The number of coins the user possesses.
    """
    # Renamed parameter 'user_name' to 'username' for consistency with variable names
    score = session.exec(select(User.coins).where(User.username == username)).first()
    return score


@app.post("/score")
def update_score(
    coin_data: CoinSchema,
    session: Session = Depends(get_session),
):
    """
    Updates the score for the currently authenticated user.

    Returns:
        Dict: Message, username, new coins
    """
    # 1. Get the user
    user = session.exec(select(User).where(User.username == coin_data.token)).first()
    
    # 2. Check if user exists - otherwise return 404
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 3. Adjust coin values
    user.coins = coin_data.coins
    
    # 4. Safe changes to database
    session.add(user)
    session.commit()
    session.refresh(user)

    return {"message": f"Coins for user {user.username} successfully updated", "user": user.username, "coins": user.coins}


@app.post("/create_class")
def create_class(class_name: str, session: Session = Depends(get_session)):
    """
    Creates a new school class.

    Args:
        class_name (str): Name of the class to create.
        session (Session): Database session dependency.

    Returns:
        dict: Success message.
    """
    school_class = SchoolClass(name=class_name)
    session.add(school_class)
    session.commit()
    session.refresh(school_class)
    return {"message": "Class created successfully"}


@app.get("/get_classes")
def get_classes(session: Session = Depends(get_session)):
    """
    Retrieves a list of all school classes.

    Args:
        session (Session): Database session dependency.

    Returns:
        list[SchoolClass]: List of class objects.
    """
    current_classes = session.exec(select(SchoolClass)).all()
    return current_classes


@app.get("/get_class_id")
def get_class_id(username: str, session: Session = Depends(get_session)):
    """
    Retrieves the class ID associated with a user.

    Args:
        username (str): The username to query.
        session (Session): Database session dependency.

    Raises:
        HTTPException: If the class ID is not found.

    Returns:
        int: The ID of the class.
    """
    class_id = session.exec(
        select(User.class_id).where(User.username == username)
    ).first()
    if not class_id:
        raise HTTPException(status_code=400, detail="Class ID not found")
    return class_id


@app.get("/get_class_name")
def get_class_name(class_id: int, session: Session = Depends(get_session)):
    """
    Retrieves the name of a class by its ID.

    Args:
        class_id (int): The ID of the class.
        session (Session): Database session dependency.

    Raises:
        HTTPException: If the class is not found.

    Returns:
        str: The name of the class.
    """
    class_name = session.exec(
        select(SchoolClass.name).where(SchoolClass.id == class_id)
    ).first()
    if not class_name:
        raise HTTPException(status_code=400, detail="Class not found")
    return class_name


@app.get("/get_class_ranking")
def get_class_ranking(class_id: int, session: Session = Depends(get_session)):
    """
    Retrieves a ranking of users within a specific class based on coins.

    Args:
        class_id (int): The ID of the class to rank.
        session (Session): Database session dependency.

    Raises:
        HTTPException: If no ranking data is found.

    Returns:
        list: List of mappings containing username and coins, ordered by coins descending.
    """
    users_by_class = (
        session.exec(
            select(User.username, User.coins)
            .where(User.class_id == class_id)
            .order_by(User.coins.desc())
        )
        .mappings()
        .all()
    )

    if not users_by_class:
        raise HTTPException(status_code=400, detail="Class ranking not found")
    return users_by_class

@app.get("/get_users")
def get_users(session: Session = Depends(get_session)):
    """
    Returns a list of all configured Users (without password ;)).
    """
    return session.exec(select(User.username, User.coins, User.class_id)).mappings().all()

@app.get("/health")
def return_status():
    """
    Returns a string if API is running.
    """
    return {"message": "Running!"}
