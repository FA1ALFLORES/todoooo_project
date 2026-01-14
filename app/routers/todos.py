""" Модуль определяет роутер для API задач """
from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app import crud, schemas
from app.database import get_db

# Создаем роутер с префиксом и тегами
# 1. Модульность (можно разнести по разным файлам)
# 2. Переиспользование (можно подключить к разным приложениям)
# 3. Автодокументирование (теги группируют эндпоинты в Swagger
router = APIRouter(
    prefix="/todos", tags=["todos"]
)

@router.get(
    "/",
    response_model=schemas.TodoList,
    summary="Получить список задач",
    description="""
    Возвращает пагинированный список задач с возможностью фильтрации и сортировки.
    """,
    # Примеры для Swagger
    responses={
        200: {
            "description": "Успешный ответ со списком задач",
            "content": {
                "application/json": {
                    "example": {
                        "todos": [
                            {
                                "id": 1,
                                "title": "Пример задачи",
                                "description": "Описание",
                                "is_completed": False,
                                "priority": 2,
                                "created_at": "2024-01-15T10:30:00Z"
                            }
                        ],
                        "total": 100,
                        "page": 1,
                        "size": 10
                    }
                }
            }
        }
    }
) 
def read_todos(
    # Параметры запроса с валидацией
    # ВЫБОР: Query параметры вместо path/body потому что:
    # 1. GET запросы используют query parameters
    # 2. Кэширование (query string часть URL)
    # 3. Простота тестирования в браузере
    
    skip: int = Query(
        default=0,
        ge=0,  # greater or equal (>= 0)
        description="Количество записей для пропуска (offset)",
        example=0
    ),
    
    limit: int = Query(
        default=100,
        ge=1,      # >= 1
        le=500,    # <= 500 (защита от слишком больших запросов)
        description="Максимальное количество записей на странице",
        example=10
    ),
    
    completed: Optional[bool] = Query(
        default=None,
        description="Фильтр по статусу выполнения",
        example=False
    ),
    
    priority: Optional[int] = Query(
        default=None,
        ge=1,  # >= 1
        le=3,  # <= 3 (приоритеты 1, 2, 3)
        description="Фильтр по приоритету (1-высокий, 2-средний, 3-низкий)",
        example=2
    ),
    
    sort_by: str = Query(
        default="created_at",
        description="Поле для сортировки",
        example="priority",
        # Можно ограничить допустимые значения:
        # enum=["id", "title", "priority", "created_at", "updated_at"]
    ),
    
    sort_order: str = Query(
        default="desc",
        description="Порядок сортировки",
        example="asc",
        regex="^(asc|desc)$"  # Регулярка для валидации
    ),
    
    
    db: Session = Depends(get_db)
):
    
    # Получаем задачи через CRUD слой
    todos = crud.get_todos(
        db = db,
        skip = skip,
        limit = limit,
        completed = completed,
        priority = priority,
        sort_by = sort_by,
        sort_order = sort_order
    )
    
    # Получаем общее количество для пагинации
    total = crud.get_todos_count(db=db, completed = completed)
    
    # Возвращаем структурированный ответ
    return {
        "todos": todos,
        "total": total,
        "page": skip // limit + 1,
        "size": limit
    }
    
@router.get(
    "/{todo_id}",
    response_model=schemas.Todo,
    summary="Получить задачу по ID",
    description="Возвращает задачу по её уникальному идентификатору.",
    responses={
        200: {"description": "Задача найдена"},
        404: {
            "description": "Задача не найдена",
            "content": {
                "application/json": {
                    "example": {"detail": "Задача не найдена"}
                }
            }
        },
        422: {"description": "Некорректный ID"}
    }
)  

def read_todo(
     todo_id: int = Path(
        ...,
        title="ID задачи",
        description="Уникальный идентификатор задачи",
        ge=1,  # ID должен быть >= 1
        example=1
    ),
    db: Session = Depends(get_db)
):
    """Получение конкретной задачи"""
    db_todo = crud.get_todo(db, todo_id = todo_id)
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача не найдена"
        )
    return db_todo
    
@router.post("/",
    response_model=schemas.Todo,
    status_code=status.HTTP_201_CREATED,  # 201 Created вместо 200 OK
    summary="Создать новую задачу",
    description="Создает новую задачу с переданными данными.",
    responses={
        201: {"description": "Задача успешно создана"},
        400: {"description": "Некорректные входные данные"},
        422: {"description": "Ошибка валидации"}
    }
)
def create_todo(
    todo: schemas. TodoCreate,
    db: Session = Depends(get_db)
):
    """Создание новой задачи"""
    return crud.create_todo(db=db, todo=todo)
    
@router.put(
    "/{todo_id}",
    response_model=schemas.Todo,
    summary="Обновить задачу",
    description="Обновляет существующую задачу по ID. Все поля опциональны, но хотя бы одно должно быть указано.",
    responses={
            200: {"description": "Задача успешно обновлена"},
            400: {"description": "Некорректные входные данные"},
    }
)
def update_todo(
    todo_id: int = Path(..., ge=1, example=1),
    
    # Тело запроса для обновления
    # ВЫБОР: TodoUpdate схема (все поля optional) для PATCH-семантики
    todo_update: schemas.TodoUpdate,
    
    db: Session = Depends(get_db)
): 
    
    """Обновление существующей задачи"""
    db_todo = crud.update_todo(db, todo_id=todo_id, todo_update=todo_update)
    
    if db_todo is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Задача не найдена"
        )
    return db_todo

@router.delete(
        "/{todo_id}",
        status_code=status.HTTP_204_NO_CONTENT,  # 204 No Content вместо 200 OK
        summary="Удалить задачу",
        description="Удаляет задачу по ID.",
        responses={
                204: {"description": "Задача успешно удалена"},
                404: {"description": "Задача не найдена"}
        }
)    
def delete_todo(
        todo_id: int = Path(..., ge=1, example=1),
        db: Session = Depends(get_db)
):
    """Удаление задачи"""
    db_todo = crud.delete_todo(db, todo_id=todo_id)
    
    if db_todo is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Задача не найдена"
                )
        
@router.patch(
    "/{todo_id}/complete",
    response_model=schemas.Todo,
    summary="Отметить задачу как выполненную",
    description="Отмечает задачу как выполненную (устанавливает is_completed=true).",
    responses={
        200: {"description": "Задача отмечена как выполненная"},
        404: {"description": "Задача не найдена"},
        400: {"description": "Задача уже выполнена"}  # если добавить проверку
    }
)  
def complete_todo(
        todo_id: int = Path(..., ge=1, example=1),
        db: Session = Depends(get_db)
):
    """Отметить задачу как выполненную"""
    db_todo = crud.complete_todo(db, todo_id=todo_id)
    
    if db_todo is None:
        raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Задача не найдена"
                )
    return db_todo

@router.get(
        "/search",
        response_model=List[schemas.Todo],
        summary="Поиск задач",
        description="Ищет задачи по заголовку описания",
        responses={
                200: {"description": "Успешный поиск"},
                400: {"description": "Некорректный запрос"}
        }
)    
def search_todos(
        # Query параметр для поиска
        q: str = Query(
            ...,
            min_length=1,
            max_length=100,
            description="Строка для поиска по заголовку или описанию задачи",
            example="купить"
        ),
        skip: int = Query(0, ge=0, description="Пропустить первых N результатов"),
        limit: int = Query(10, ge=1, le=100, description="Максимальное кол-во результатов"),
        db: Session = Depends(get_db)
):
    """Поиск задач по заголовку или описанию"""
    todos = crud.search_todos(db, search_query=q, skip=skip, limit=limit)
    return todos