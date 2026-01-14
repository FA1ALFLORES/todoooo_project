"""Модуль содержит CRUD (Create, Read, Update, Delete) операции. Отделяет бизнес-логику от работы с базой данных"""
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, or_
from typing import List, Optional
from app import models, schemas  # Импортируем наши модели и схемы


def get_todo(db: Session, todo_id: int) -> Optional[models.Todo]:
    """Получает задачу по ID"""
    return db.query(models.Todo).filter(models.Todo.id == todo_id).first()

def get_todos(
        db: Session,
        skip: int = 0,
        limit: int = 100, 
        completed: Optional[bool] = None,
        priority: Optional[int] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
) -> List[models.Todo]:
    
    """Получить список задач"""
    query = db.query(models.Todo)
    if completed is not None:
        query = query.filter(models.Todo.is_completed == completed)
        
    if priority is not None:
        # Валидируем значение приоритета
        if 1 <= priority <= 3:
            query = query.filter(models.Todo.priority == priority)
    
    # Применяем сортировку        
    sort_column = getattr(models.Todo, sort_by, models.Todo.created_at)
    if sort_order == "desc":
        query = query.order_by(asc(sort_column))
    else: 
        query = query.order_by(desc(sort_column))  # desc по умолчанию
        
    return query.offset(skip).limit(limit).all()

def create_todo(db: Session, todo: schemas.TodoCreate) -> models.Todo:
    """Создает новую задачу"""
    db_todo = models.Todo(
        title=todo.title,
        description=todo.description,
        priority = todo.priority.value # Конвертируем Enum в значение
    )
    
    db.add(db_todo)
    
    db.commit()
    # Обновляем объект из БД (получаем id, created_at и т.д.)
    db.refresh(db_todo)
    
    return db_todo
         
def update_todo(
    db: Session, 
    todo_id: int, 
    todo_update: schemas.TodoUpdate
) -> Optional[models.Todo]:
    """
    Обновить существующую задачу (partial update).
    """
    db_todo = get_todo(db, todo_id)
    
    if not db_todo:
        return None
    
    # В Pydantic 2.0 используем model_dump вместо dict
    # exclude_unset=True - только те поля, которые были переданы
    update_data = todo_update.model_dump(exclude_unset=True)
    
    # Обрабатываем priority отдельно
    if "priority" in update_data and update_data["priority"] is not None:
       if hasattr(update_data["priority"],'value'):
            update_data["priority"] = update_data["priority"].value
    
    # Применяем изменения
    for field, value in update_data.items():
        setattr(db_todo, field, value)
    
    db.commit()
    db.refresh(db_todo)
    
    return db_todo
     

def delete_todo(db: Session, todo_id: int) -> Optional[models.Todo]:
    """Удалить задачу по ID"""

    db_todo = get_todo(db, todo_id)
    if db_todo:
        db.delete(db_todo)
        db.commit()
    
    return db_todo
   
def search_todos(
        db: Session,
        search_query: str,
        skip: int = 0,
        limit: int = 100
        ) -> List[models.Todo]: 
    """Поиск задач по названию или описанию"""
    return db.query(models.Todo).filter(
        or_(
            models.Todo.title.ilike(f"%{search_query}%"),
            models.Todo.description.ilike(f"%{search_query}%")
        )
    ).offset(skip).limit(limit).all()
    
def complete_todo(db: Session, todo_id: int) -> Optional[models.Todo]:
    """Отметить задачу как выполненную"""
    db_todo = get_todo(db, todo_id)
    if db_todo:
        db_todo.is_completed = True
        db.commit()
        db.refresh(db_todo)
    return db_todo
    
def get_todos_count(db: Session, completed: Optional[bool] = None) -> int:
    """Получить общее кол-во задач""" 
    query = db.query(models.Todo) 
    if completed is not None:
        query = query.filter(models.Todo.is_completed == completed)
    return query.count()
    