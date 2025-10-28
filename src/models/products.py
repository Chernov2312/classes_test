from pydantic import BaseModel
from database import Postgres
import bcrypt
from typing import List, Optional

class User(BaseModel, Postgres):
    user_id: int
    username: str
    password: str
    user_email: str