import asyncio
import sys
import os

# Добавляем текущую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import User, Orders

async def main():
    print("Starting application...")
    
    try:
        # Инициализация всех таблиц
        await User.create_db()
        await Orders.create_db()
        
        print("All database tables initialized successfully")
        
        # Тестирование функциональности
        await test_functionality()
        
    except Exception as e:
        print(f"Error: {e}")

async def test_functionality():
    """Тестирование основных функций приложения"""
    try:
        # Создание тестового пользователя
        user = await User.create_user(
            username="test_user",
            password="test_password",
            user_email="test@example.com"
        )
        print(f"Created user: {user.username}")
        
        # Получение всех пользователей
        users = await User.get_all_users()
        print(f"Total users: {len(users)}")
        
    except Exception as e:
        print(f"Test functionality error: {e}")

if __name__ == "__main__":
    asyncio.run(main())