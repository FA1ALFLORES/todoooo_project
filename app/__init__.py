"""
Скрипт инициализации базы данных.
Создает таблицы и добавляет тестовые данные.
"""

from sqlalchemy import text
from app.database import engine
from app.models import Base
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """
    Инициализирует базу данных:
    1. Создает таблицы
    2. Создает индексы
    3. Добавляет тестовые данные
    """
    
    logger.info("Начинаем инициализацию базы данных...")
    
    try:
        # 1. Создаем таблицы
        logger.info("Создание таблиц...")
        Base.metadata.create_all(bind=engine)
        logger.info(" Таблицы созданы успешно")
        
        # 2. Создаем индексы
        logger.info("Создание индексов...")
        create_indexes()
        
        # 3. Добавляем тестовые данные
        logger.info("Добавление тестовых данных...")
        seed_database()
        
        logger.info(" База данных инициализирована успешно!")
        
    except Exception as e:
        logger.error(f" Ошибка при инициализации БД: {e}")
        raise

def create_indexes():
    """Создает индексы для оптимизации запросов."""
    
    # SQL запросы для создания индексов
    indexes_sql = [
        # Индекс для поиска по заголовку
        "CREATE INDEX IF NOT EXISTS idx_todos_title ON todos(title)",
        
        # Индекс для фильтрации по статусу
        "CREATE INDEX IF NOT EXISTS idx_todos_is_completed ON todos(is_completed)",
        
        # Индекс для фильтрации по приоритету
        "CREATE INDEX IF NOT EXISTS idx_todos_priority ON todos(priority)",
        
        # Составной индекс для частых запросов
        """CREATE INDEX IF NOT EXISTS idx_todos_status_priority 
           ON todos(is_completed, priority, created_at)""",
        
        # Индекс для сортировки по дате
        "CREATE INDEX IF NOT EXISTS idx_todos_created_at ON todos(created_at DESC)",
    ]
    
    with engine.begin() as conn:  # engine.begin() автоматически коммитит
        for sql in indexes_sql:
            try:
                conn.execute(text(sql))
                logger.debug(f"Создан индекс: {sql[:50]}...")
            except Exception as e:
                logger.warning(f"Не удалось создать индекс: {e}")

def seed_database():
    """Добавляет тестовые данные в базу."""
    
    # Проверяем, есть ли уже данные
    check_sql = "SELECT COUNT(*) as count FROM todos"
    
    with engine.begin() as conn:
        result = conn.execute(text(check_sql)).first()
        
        # Если уже есть данные, не добавляем повторно
        if result and result.count > 0:
            logger.info(f"В базе уже есть {result.count} записей, пропускаем добавление")
            return
        
        # SQL для вставки тестовых данных
        insert_sql = """
        INSERT INTO todos (title, description, is_completed, priority) VALUES
            ('Изучить FastAPI', 'Прочитать документацию FastAPI', false, 1),
            ('Настроить Docker', 'Создать Dockerfile', true, 1),
            ('Купить продукты', 'Молоко, хлеб, яйца', false, 3),
            ('Заплатить за интернет', 'Оплатить счет', false, 2),
            ('Прочитать книгу', 'Закончить книгу "Чистый код"', false, 2)
        """
        
        try:
            conn.execute(text(insert_sql))
            logger.info(" Тестовые данные добавлены")
        except Exception as e:
            logger.error(f"Ошибка при добавлении тестовых данных: {e}")

def add_table_comments():
    """Добавляет комментарии к таблицам и колонкам."""
    
    comments_sql = [
        "COMMENT ON TABLE todos IS 'Таблица для хранения задач (todo items)'",
        "COMMENT ON COLUMN todos.id IS 'Уникальный идентификатор задачи'",
        "COMMENT ON COLUMN todos.title IS 'Заголовок задачи (обязательный)'",
        "COMMENT ON COLUMN todos.description IS 'Подробное описание задачи'",
        "COMMENT ON COLUMN todos.is_completed IS 'Статус выполнения'",
        "COMMENT ON COLUMN todos.priority IS 'Приоритет: 1-высокий, 2-средний, 3-низкий'",
        "COMMENT ON COLUMN todos.created_at IS 'Дата и время создания'",
        "COMMENT ON COLUMN todos.updated_at IS 'Дата и время обновления'",
    ]
    
    with engine.begin() as conn:
        for sql in comments_sql:
            try:
                conn.execute(text(sql))
            except Exception:
                # Некоторые БД не поддерживают COMMENT
                pass

if __name__ == "__main__":
    """Точка входа при прямом запуске скрипта."""
    init_database()