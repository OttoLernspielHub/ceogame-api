import logging
from typing import Generator
from sqlmodel import Session, SQLModel, create_engine, select
from models import User, SchoolClass

# Configure logging
logger = logging.getLogger("uvicorn")

# Database configuration
SQLITE_FILE_NAME = "database.db"
SQLITE_URL = f"sqlite:///{SQLITE_FILE_NAME}"

# Create the database engine
# check_same_thread=False is required for SQLite when used with FastAPI
engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False})


def create_db_and_tables() -> None:
    """
    Initializes the database by creating all tables defined in models.py.
    """
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """
    Dependency function to provide a database session.

    Yields:
        Session: An active database session.
    """
    with Session(engine) as session:
        yield session


def create_user(
    hashed_password: str, school_class: str, username: str, coins: int
) -> None:
    """
     seeds the database with a user and, if provided, a school class.
     Checks if the user and class already exists to avoid duplicates.

    Args:
        hashed_password (str): The pre-hashed password for the user.
        school_class (str): The class name for the new school class.
    """
    with Session(engine) as session:
        # Check if admin user already exists
        existing_user = session.exec(
            select(User).where(User.username == username)
        ).first()
        if existing_user:
            logger.info(f"User {username} already exists. Skipping creation.")
            return

        # Check if school_class exists, otherwise create it
        user_class = session.exec(
            select(SchoolClass).where(SchoolClass.name == school_class)
        ).first()

        if not user_class:
            logger.info(f"School class '{school_class}' not found. Creating it.")
            user_class = SchoolClass(name=school_class)
            session.add(user_class)
            session.commit()
            session.refresh(user_class)

        # Create the admin user
        # Note: We rely on admin_class.id being populated after refresh
        user = User(
            username=username,
            hashed_password=hashed_password,
            class_id=user_class.id,
            coins=coins,
        )
        session.add(user)
        session.commit()
        logger.info(f"User {username} successfully created. Provided information:")
        logger.info(
            f"Username: {username}, school_class: {school_class}, coins: {coins}"
        )
