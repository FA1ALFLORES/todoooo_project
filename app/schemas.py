""" Модуль определяет Pydantic-схемы для валидации входных данных """
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime # Импортируем типы данных
from typing import Optional, List # Импортируем типы данных
from enum import IntEnum # Импортируем IntEnum для типизированных полей


class PrioretyEnum(IntEnum):
    """Enum для приоритета задачи"""
    HIGH = 1
    MEDIUM = 2
    LOW = 3
    
class TodoBase(BaseModel):
    """Базовая схема для создания задачи"""
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=255,
        description="Название задачи",
        examples=["Купить продукты"]
        )
    
    description: Optional[str] = Field(
        None, 
        description="Подробное описание задачи",
        examples=["Молоко, хлеб, яйца, фрукты"]
        )

    priority: PrioretyEnum = Field(
       default=PrioretyEnum.MEDIUM,
       description="Приоритет задачи",
        )
    
class TodoCreate(TodoBase):
        """ Схема для создания новой задачи"""
        pass
    
class TodoUpdate(BaseModel):
    """Схема для обновления задачи"""
    title: Optional[str] = Field(
        None, 
        min_length=1, 
        max_length=255,
        description="Название задачи",
        )
    
    description: Optional[str] = Field(
        None, 
        description="Подробное описание задачи",
    )
    
    is_completed: Optional[bool] = Field(
        None, 
        description="Статус выполнения задачи",
    )
    
    priority: Optional[PrioretyEnum] = Field(
        None, 
        description="Приоритет задачи",
    )
    
    model_confing = ConfigDict( 
        extra='ignore', # Разрешаем дополнительные поля (будут проигнорированы)
        json_schema_extra={   # Пример JSON для документации
            "example": {
                "title": "Купить продукты",
                "is_completed": True,
                "priority": 1
            }
        }                       
    )
    
class Todo(TodoBase):
    """Наследует TodoBase и добавляет поля из БД"""   
    # ID задачи (только для чтения)
    id: int
    #  Флаг выполнения
    is_completed: bool 
    # Дата создания
    created_at: datetime
    # Дата обновления (может быть None для новых записей)
    updated_at: Optional[datetime] = None
    # Конфигурация для работы с ORM
    model_config = ConfigDict(
        from_attributes=True,# Ранее orm_mode=True в Pydantic v1
        # Позволяет создавать экземпляры из SQLAlchemy объектов
    )
    
class TodoList(BaseModel):
    """Схема для списка задач"""
    # Список задач
    todos: List[Todo] 
    
    total: int = Field(
        ..., 
        description="Общее количество задач"
    )
    
    page: int = Field(
        ..., 
        description="Текущая страница"
    )
    
    size: int = Field(
        ..., 
        description="Размер страницы"
    )
    
    
class ErrorResponse(BaseModel):
    """Схема для ответа с ошибкой"""
    detail: str = Field(
        ..., 
        description="Описание ошибки",
        examples=["Задача не найдена"]
    )
    
    status_code : int = Field(
        ...,
        description=" HTTP статус код",
        examples=[404]
    )
