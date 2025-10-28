from pydantic import BaseModel
from database import Postgres
import bcrypt
from typing import List, Optional

class User(BaseModel, Postgres):
    user_id: int
    username: str
    password: str
    user_email: str
    
    @staticmethod
    async def create_db():
        await User._execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            user_email VARCHAR(100) UNIQUE NOT NULL
        )
        """)
    
    @classmethod
    async def get_all_users(cls) -> List['User']:
        records = await cls._fetch("SELECT * FROM users")
        users = []
        for record in records:
            user = cls(
                user_id=record['user_id'],
                username=record['username'],
                password=record['password'],
                user_email=record['user_email']
            )
            users.append(user)
        return users
    
    @classmethod
    async def get_user_by_id(cls, id: int) -> Optional['User']:
        records = await cls._fetch("SELECT * FROM users WHERE user_id = $1", id)
        if records:
            record = records[0]
            return cls(
                user_id=record['user_id'],
                username=record['username'],
                password=record['password'],
                user_email=record['user_email']
            )
        return None
    
    @classmethod
    async def get_user_by_username(cls, username: str) -> Optional['User']:
        records = await cls._fetch("SELECT * FROM users WHERE username = $1", username)
        if records:
            record = records[0]
            return cls(
                user_id=record['user_id'],
                username=record['username'],
                password=record['password'],
                user_email=record['user_email']
            )
        return None
    
    @classmethod
    async def create_user(cls, username: str, password: str, user_email: str) -> 'User':
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        record = await cls._fetchrow("""
            INSERT INTO users (username, password, user_email) 
            VALUES ($1, $2, $3)
            RETURNING user_id, username, password, user_email
        """, username, hashed_password, user_email)
        
        if record is None:
            raise Exception("Failed to create user")
        
        return cls(
            user_id=record['user_id'],
            username=record['username'],
            password=record['password'],
            user_email=record['user_email']
        )
    
    def verify_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode('utf-8'), self.password.encode('utf-8'))