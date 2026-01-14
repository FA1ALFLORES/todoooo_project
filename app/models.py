"""Модуль определяет модели базы данных (таблицы) через SQLAlchemy ORM"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
import enum  # Импортируем Enum для типизированных полей
from app.database import Base # Импортируем базовый класс для моделей

class PriorityEnum(enum.Enum):
    """Enum для приоритета задачи"""
    HIGH = 1
    MEDIUM = 2
    LOW = 3
    
class Todo(Base):
    # Имя таблицы в базе данных
    __tablename__ = "todos"
    
    # Первичный ключ с автоинкрементом
    id = Column(
            Integer, 
            primary_key=True, # Указываем, что это первичный ключ
            index= True,   # Создаем индекс для ускорения поиска по id
    )    
    
    # Заголовок задачи
    title =Column(
            String(255), # Максимальная длина заголовка - 255 символов
            nullable=False, # Обязательное поле
            index= True, # Создаем индекс для ускорения поиска по заголовку
    )
    
    # Описание задачи
    # ВЫБОР: Text вместо String потому что:
    # 1. Без ограничения длины (для длинных описаний)
    # 2. TEXT тип в PostgreSQL оптимизирован для больших текстов
    description = Column(
        Text, # Текст без ограничения длины
        nullable=True, # Описание необязательное поле
    )
    
    # Флаг выполнения
    is_completed = Column(
            Boolean, # Тип данных - логическое значение
            default=False, # Значение по умолчанию - False
            index= True, # Создаем индекс для ускорения поиска по флагу выполнения
    )
    
    # Приоритет задачи
    property = Column(
        Integer,
        default=PriorityEnum.MEDIUM.value, # Приоритет по умолчанию - средний
        nullable=False,
    )
    
    # Дата и время создания записи
    created_at = Column(
            DateTime(timezone=True), # Дата и время с временной зоной
            server_default=func.now(), # Значение по умолчанию - текущее время сервера
    )
    
    # Дата и время последнего обновления
    update_at = Column(
            DateTime(timezone=True), # Дата и время с временной зоной
            onupdate = func.now(), # Обновляется автоматически при изменении записи
    )
    # ВЫБОР: Добавляем __repr__ для удобства отладки
    def __repr__(self):
        """Возвращает строковое представление объекта Todo"""
        return f"<Todo(id={self.id}, title='{self.title}')>"