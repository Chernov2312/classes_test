import os
import asyncpg
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

class Postgres:
    _pool = None
    
    @staticmethod
    async def _get_pool():
        if Postgres._pool is None:
            Postgres._pool = await asyncpg.create_pool(
                user=os.getenv('DB_USER', 'habrpguser'),
                password=os.getenv('DB_PASSWORD', 'pgpwd4habr'),
                database=os.getenv('DB_NAME', 'habrdb'),
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DB_PORT', 5432)),
                min_size=1,
                max_size=10,
                max_queries=50000,
                max_inactive_connection_lifetime=300,
                timeout=30,
                command_timeout=60
            )
        return Postgres._pool
    
    @staticmethod
    async def close_pool():
        if Postgres._pool is not None:
            await Postgres._pool.close()
            Postgres._pool = None
    
    @staticmethod
    async def _execute(query: str, *args) -> str:
        pool = await Postgres._get_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(query, *args)
            return result
    
    @staticmethod
    async def _fetch(query: str, *args) -> List[asyncpg.Record]:
        pool = await Postgres._get_pool()
        async with pool.acquire() as conn:
            result = await conn.fetch(query, *args)
            return result
    
    @staticmethod
    async def _fetchrow(query: str, *args) -> Optional[asyncpg.Record]:
        pool = await Postgres._get_pool()
        async with pool.acquire() as conn:
            result = await conn.fetchrow(query, *args)
            return result
    
    @staticmethod
    async def _fetchval(query: str, *args) -> Any:
        pool = await Postgres._get_pool()
        async with pool.acquire() as conn:
            result = await conn.fetchval(query, *args)
            return result