"""Модуль для работы с базой данных"""

from sqlalchemy import create_engine # 1. Новая, более чистая API
from sqlalchemy.orm import sessionmaker # 3. Улучшенная система типов
from sqlalchemy.ext.declarative import declarative_base # 2. Поддержка async/await
import os 
from dotenv import load_dotenv # Импортируем модули для работы с переменными окружения

# Загружаем переменные окружения из .env файла
# ВЫБОР: python-dotenv вместо ручного чтения файла
load_dotenv()

# Получаем URL базы данных из переменных окружения
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    # Значение по умолчанию для локальной разработки
    # ВЫБОР: Указываем значения по умолчанию для удобства разработки
    "postgresql://todo_user:todo_password@localhost:5432/todo_db"
)

# Создаем движок SQLAlchemy для подключения к БД
# 1. echo=True только для разработки (логирует SQL запросы)
# 2. pool_size=20 для управления пулом соединений
# 3. max_overflow=30 для обработки пиковых нагрузок
engine = create_engine(DATABASE_URL, 
                        # echo=True,  # Раскомментировать для отладки SQL запросов
                       pool_size=20,  # Размер пула соединений
                       max_overflow=30,  # Максимальное количество соединений сверх pool_size
                       pool_pre_ping=True,   # Проверка соединений перед использованием
                       )

# Создаем фабрику сессий (session factory)
# ВЫБОР: sessionmaker потому что:
# 1. Единая точка создания сессий
# 2. Настройка параметров для всех сессий
# 3. Интеграция с FastAPI Dependency Injection
SessionLocal = sessionmaker(autocommit=False, # Отключаем авто-коммит для контроля транзакций
                            autoflush=False,  # Отключаем авто-сброс для производительности
                            bind=engine,   # Привязываем к движку
                            )

# Создаем базовый класс для декларативных моделей
Base = declarative_base()

# Функция-генератор для получения сессии БД
def get_db():
    
    db = SessionLocal()
    try:
        
        yield db
    finally:
        # Всегда закрываем сессию, даже при исключениях
        # ВЫБОР: finally блок гарантирует закрытие соединения
        db.close()