from typing import Optional
from sqlmodel import Field, SQLModel


class SchoolClass(SQLModel, table=True):
    """
    Represents a school class entity in the database.

    Attributes:
        id (Optional[int]): The primary key of the school class.
        name (str): The name of the school class.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str


class User(SQLModel, table=True):
    """
    Represents a user entity in the database.

    Attributes:
        id (Optional[int]): The primary key of the user.
        username (str): Unique username.
        hashed_password (str): The securely hashed password.
        class_id (int): Foreign key referencing the SchoolClass.
        coins (int): The amount of currency the user possesses.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    class_id: int = Field(foreign_key="schoolclass.id")
    coins: int = 0
