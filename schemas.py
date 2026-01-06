from sqlmodel import SQLModel
from pydantic import BaseModel


class UserCreate(SQLModel):
    """
    Data transfer object (DTO) for creating a new user.

    Attributes:
        username (str): The desired username.
        password (str): The raw password (will be hashed later).
        class_id (int): The ID of the class the user belongs to.
        coins (int): Initial coin balance (default is 0).
    """

    username: str
    password: str
    class_id: int
    coins: int = 0


class LoginSchema(BaseModel):
    """
    Schema for user authentication data.

    Attributes:
        username (str): The username provided for login.
        password (str): The raw password provided for login.
    """

    username: str
    password: str


class CoinSchema(BaseModel):
    """
    Schema for updating coins for a user.

    Attributes:
        token (str): Token from the user.
        new_coins (int): The amount of coins that should be set.
    """

    token: str
    coins: int
