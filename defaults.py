import os
import logging
from typing import List, Dict, Any

# internal imports
from security import get_password_hash
from database import create_user

# Configure logger
logger = logging.getLogger("uvicorn")


def _get_default_user_config(admin_pw: str, user_pw: str) -> List[Dict[str, Any]]:
    """
    Generates the configuration list for default users.

    This separates the data definition from the execution logic (Separation of Concerns).

    Args:
        admin_pw (str): The plain text password for the admin.
        user_pw (str): The plain text password for standard users.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing user details.
    """
    return [
        {
            "username": "admin",
            "school_class": "admin",
            "coins": 9999,
            "password": admin_pw,
        },
        {"username": "Tobi", "school_class": "10a", "coins": 10, "password": user_pw},
        {"username": "Jonas", "school_class": "10a", "coins": 11, "password": user_pw},
        {"username": "John", "school_class": "10a", "coins": 7, "password": user_pw},
    ]


def create_default_users() -> None:
    """
    Initializes default users in the database based on environment variables.

    Retrieves passwords from environment variables at runtime to ensure
    dependencies (like 'load_dotenv') have been executed.
    Skips creation if passwords are not set.

    Raises:
        ValueError: Implicitly if database operations fail (depending on implementation).
    """
    # 1. Retrieve sensitive data at runtime
    admin_password = os.getenv("ADMIN_PASSWORD")
    user_password = os.getenv("USER_PASSWORD")

    # 2. Validation Guard Clause
    if not admin_password or not user_password:
        logger.error(
            "Environment variables ADMIN_PASSWORD or USER_PASSWORD are missing. "
            "Default users will not be created."
        )
        return

    # 3. Fetch Data Configuration
    default_users = _get_default_user_config(admin_password, user_password)

    logger.info("Starting creation of default users and admin...")

    # 4. Execution Logic
    for user_data in default_users:
        hashed_pw = get_password_hash(user_data["password"])

        create_user(
            username=user_data["username"],
            school_class=user_data["school_class"],
            coins=user_data["coins"],
            hashed_password=hashed_pw,
        )

        logger.debug(f"Processed user: {user_data['username']}")

    logger.info("Default users initialization completed.")
