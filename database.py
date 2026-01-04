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

def create_admin(hashed_password: str) -> None:
    """
     seeds the database with a default admin user and an admin class.
     Checks if the admin already exists to avoid duplicates.

    Args:
        hashed_password (str): The pre-hashed password for the admin user.
    """
    with Session(engine) as session:
        # Check if admin user already exists
        existing_user = session.exec(select(User).where(User.username == "admin")).first()
        if existing_user:
            logger.info("Admin user already exists. Skipping creation.")
            return
        
        # Check if 'admin' class exists, otherwise create it
        # Logic preserved: Ensure admin class exists before assigning user
        admin_class = session.exec(select(SchoolClass).where(SchoolClass.name == "admin")).first()
        
        if not admin_class:
            logger.info("Admin class not found. Creating new 'admin' class.")
            admin_class = SchoolClass(name="admin")
            session.add(admin_class)
            session.commit()
            session.refresh(admin_class)
        
        # Create the admin user
        # Note: We rely on admin_class.id being populated after refresh
        user = User(
            username="admin", 
            hashed_password=hashed_password, 
            class_id=admin_class.id, 
            coins=9999
        )
        session.add(user)
        session.commit()
        logger.info("Admin user successfully created.")