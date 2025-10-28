from pydantic import BaseModel
from database import Postgres
from typing import List, Optional
from datetime import datetime

class Orders(BaseModel, Postgres):
    order_id: int
    user_id: int
    product_id: int
    order_date: datetime
    quantity: int
    total_price: float
    status: str
    
    @staticmethod
    async def create_db():
        await Orders._execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            total_price DECIMAL(10,2) NOT NULL CHECK (total_price >= 0),
            status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'shipped', 'delivered', 'cancelled')),
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
        """)
    
    @classmethod
    async def get_all_orders(cls) -> List['Orders']:
        records = await cls._fetch("SELECT * FROM orders")
        orders = []
        for record in records:
            order = cls(
                order_id=record['order_id'],
                user_id=record['user_id'],
                product_id=record['product_id'],
                order_date=record['order_date'],
                quantity=record['quantity'],
                total_price=float(record['total_price']),
                status=record['status']
            )
            orders.append(order)
        return orders
    
    @classmethod
    async def get_order_by_id(cls, order_id: int) -> Optional['Orders']:
        records = await cls._fetch("SELECT * FROM orders WHERE order_id = $1", order_id)
        if records:
            record = records[0]
            return cls(
                order_id=record['order_id'],
                user_id=record['user_id'],
                product_id=record['product_id'],
                order_date=record['order_date'],
                quantity=record['quantity'],
                total_price=float(record['total_price']),
                status=record['status']
            )
        return None
    
    @classmethod
    async def get_orders_by_user_id(cls, user_id: int) -> List['Orders']:
        records = await cls._fetch("SELECT * FROM orders WHERE user_id = $1", user_id)
        orders = []
        for record in records:
            order = cls(
                order_id=record['order_id'],
                user_id=record['user_id'],
                product_id=record['product_id'],
                order_date=record['order_date'],
                quantity=record['quantity'],
                total_price=float(record['total_price']),
                status=record['status']
            )
            orders.append(order)
        return orders
    
    @classmethod
    async def create_order(cls, user_id: int, product_id: int, quantity: int, total_price: float, status: str = 'pending') -> 'Orders':
        record = await cls._fetchrow("""
            INSERT INTO orders (user_id, product_id, quantity, total_price, status) 
            VALUES ($1, $2, $3, $4, $5)
            RETURNING order_id, user_id, product_id, order_date, quantity, total_price, status
        """, user_id, product_id, quantity, total_price, status)
        
        if record is None:
            raise Exception("Failed to create order")
        
        return cls(
            order_id=record['order_id'],
            user_id=record['user_id'],
            product_id=record['product_id'],
            order_date=record['order_date'],
            quantity=record['quantity'],
            total_price=float(record['total_price']),
            status=record['status']
        )