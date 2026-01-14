""" Главный файл """
# Импортируем FastAPI и middleware
# ВЫБОР: FastAPI как основной фреймворк потому что:
# 1. Высокая производительность (на основе Starlette)
# 2. Автоматическая документация OpenAPI
# 3. Поддержка async/await
# 4. Встроенная валидация через Pydantic
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import os
from dotenv import load_dotenv

# Импортируем настройки базы данных
from app.database import engine, Base
from app.routers import todos

# Загружаем переменные окружения из .env файла
load_dotenv()

# Получаем настройки из переменных окружения
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
API_PREFIX = os.getenv("API_PREFIX", "")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

# Создаем таблицы в БД
if os.getenv("RUN_MIGRATIONS", "false").lower() == "true":
    try:
        Base.metadata.create_all(bind=engine)
        print("Таблицы базы данных созданы")
    except Exception as e:
        print(f" Ошибка при создании таблиц: {e}")
        print(" Убедитесь, что PostgreSQL запущен и доступен")
       
app = FastAPI(
    title=" Todo List API",
    description="API для управления задачами",
    version="1.0.0",
    # Контакты для документации
    contact={
        "name": "Dev",
        "email": "dev@dev.com"
    },
    
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT"
    },
    # Настройки OpenAPI документации
    docs_url="/docs" if DEBUG else None, # Отключаем docs в production
    redoc_url="/redoc" if DEBUG else None, # Отключаем redoc в production
    
    openapi_url = f"/openapi.json" if DEBUG else None, # Отключаем openapi в production
    
    debug=DEBUG # Включаем/выключаем debug режим
)        


# CORS middleware
# ВЫБОР: CORSMiddleware потому что:
# 1. Безопасность (контроль доступа к API)
# 2. Необходим для веб-приложений на другом домене
# 3. Предотвращает CSRF атаки   
app.add_middleware(
    CORSMiddleware, 
    allow_origins=ALLOWED_ORIGINS, # Разрешенные домены
    allow_credentials=True,  # Разрешить cookies
    allow_methods=["*"],  # Разрешить все HTTP методы
    allow_headers=["*"], # Разрешить все заголовки
    # expose_headers=["X-Total-Count"],  # Доп. заголовки для клиента
)        
# Trusted Host middleware
# ВЫБОР: Только для production потому что:
# 1. Защита от Host header атак
# 2. Предотвращает cache poisoning        
if not DEBUG:
    app.add_middleware(
        TrustedHostMiddleware, 
        allowed_hosts=ALLOWED_HOSTS,
    )        

# GZip middleware
# ВЫБОР: Только для production потому что:
# 1. Уменьшает размер ответов
# 2. Ускоряет передачу данных
# 3. Нагрузка на CPU (компрессия)
app.add_middleware(
    GZipMiddleware, 
    minimum_size=1000, # Сжимать только ответы > 1000 байт
)    
# Подключаем роутер задач
# ВЫБОР: app.include_router с префиксом потому что:
# 1. Модульность (можно отключать/включать роутеры)
# 2. Версионирование API (/api/v1/todos)
# 3. Организация кода
app.include_router(
    todos.router, 
    prefix=API_PREFIX # Например: /api/v1
)

@app.get("/")
def read_root():
    """Корневой эндпоинт"""
    return {
        "message": "Добро пожаловать в Todo List API!",
        "version": "1.0.0",
        "docs": "/docs" if DEBUG else None,
        "endpoints": {
            "todos": "/todos",
            "health": "/health",
            "openapi": "/openapi.json" if DEBUG else None
        },
        "status": "operational"
    }

@app.get("/health")      
def health_check():
    """Health check эндпоинт. Используется для мониторинга (Kubernetes, Docker, etc.)"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-15T10:30:00Z",  # В реальности: datetime.now().isoformat()
        "service": "todo-api",
        "database": "connected"  # Нужно проверить реальное подключение
    } 
    
    
@app.get("/info")
def get_info():
    """Информация о приложении и окружении. Полезно для отладки."""
    import sys 
    import platform
    
    return {
        "python_version": sys.version,  # Версия Python
        "platform": platform.platform(),  # Платформа и ОС
        "environment": os.getvenv("ENVIRONMENT", "development"),  # Виртуальное окружение
        "debug": DEBUG,
        "database_url": os.getenv("DATABASE_URL", "not set")[:50] + "..." if os.getenv("DATABASE_URL") else "not set",
    }
    
# === ОБРАБОТКА ИСКЛЮЧЕНИЙ ===

# Можно добавить глобальные обработчики исключений:   



@app.on_event("startup")    
async def startup_event():
    """Выполняется при запуске приложения"""
    print("TODO API запущено")
    print(f"Режим отладки: {DEBUG}")
    print(f"CORS origins: {ALLOWED_ORIGINS}")
    
@app.on_event("shutdown")
async def shutdown_event():
    """Выполняется при остановке приложения"""
    print("TODO API остановлено")
    print("Завершение работы...")
    
if __name__ == "__main__":
    """Точка входа для локального запуска без Docker"""   
    import uvicorn 
    
    # Конфигурация uvicorn
    # ВЫБОР: uvicorn.run для локальной разработки потому что:
    # 1. Автоматическая перезагрузка при изменении кода
    # 2. Простая настройка
    # 3. Для production лучше использовать gunicorn + uvicorn workers
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",    # Доступно со всех интерфейсов
        port=8000,         # Порт по умолчанию для FastAPI
        reload=DEBUG,      # Автоперезагрузка в debug режиме
        log_level="info",  # Уровень логирования
        # access_log=False,  # Отключить access logs если нужно
    )