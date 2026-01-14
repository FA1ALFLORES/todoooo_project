#  Todo List API

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2CA5E0?style=for-the-badge&logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue)

Полнофункциональное REST API для управления задачами, построенное на современном стеке технологий.

##  Содержание

- [Особенности](#особенности)
- [Технологии](#технологии)
- [Быстрый старт](#быстрый-старт)
- [API Документация](#api-документация)
- [Структура проекта](#структура-проекта)
- [Разработка](#разработка)
- [Деплой](#деплой)
- [Лицензия](#лицензия)

##  Особенности

-  **Полный CRUD** для управления задачами
-  **Пагинация, фильтрация, сортировка**
-  **Поиск** по заголовку и описанию
-  **Docker контейнеризация** (PostgreSQL + FastAPI)
-  **Автоматическая документация** (Swagger/ReDoc)
-  **Валидация данных** через Pydantic
-  **Асинхронная архитектура**
-  **Готово к production** с health checks

##  Технологии

- **FastAPI** - современный, быстрый веб-фреймворк
- **PostgreSQL 15** - надежная реляционная БД
- **SQLAlchemy 2.0** - мощный ORM с async поддержкой
- **Pydantic 2.0** - валидация и сериализация данных
- **Docker & Docker Compose** - контейнеризация
- **Uvicorn** - ASGI сервер для production
- **Alembic** - система миграций (опционально)

## Быстрый старт

### Предварительные требования

- [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/)
- [Git](https://git-scm.com/downloads) (для клонирования)
- 2 ГБ свободной памяти

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd todo_project