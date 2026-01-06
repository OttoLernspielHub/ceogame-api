import os
from dotenv import load_dotenv
import logging
from security import get_password_hash
from database import create_user

# Setup logging
logger = logging.getLogger("uvicorn")

# Load default values from .env file if it exists - fallback to .env_example
if not load_dotenv(".env"):
    logger.info("No .env file found. Loading .env_example as Fallback.")
    logger.warning(
        "This is not recommended in productive operation! You should rename the file .env_example to .env and set your own values for the variables!"
    )
    load_dotenv(".env_example")

DEFAULT_ADMIN_PW = os.getenv("ADMIN_PASSWORD")
DEFAULT_USER_PW = os.getenv("USER_PASSWORD")
DEFAULT_USERS = [
    {
        "name": "admin",
        "school_class": "admin",
        "coins": 9999,
        "password": DEFAULT_ADMIN_PW,
    },
    {"name": "Tobi", "school_class": "10a", "coins": 10, "password": DEFAULT_USER_PW},
    {"name": "Jonas", "school_class": "10a", "coins": 11, "password": DEFAULT_USER_PW},
    {"name": "John", "school_class": "10a", "coins": 7, "password": DEFAULT_USER_PW},
]


def create_default_users():
    logger.info("Creating Default users, including default admin user.")
    for user in DEFAULT_USERS:
        create_user(
            hashed_password=get_password_hash(user["password"]),
            school_class=user["school_class"],
            username=user["name"],
            coins=user["coins"],
        )
