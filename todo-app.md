# Comprehensive In-Depth Tutorial: Building a Production-Ready ToDo App with Tortoise ORM, Aerich, and FastAPI (December 2025 Edition)

This tutorial is a complete, in-depth guide to using **Tortoise ORM** (v0.25.3) with **Aerich** (v0.9.2) for migrations, integrated into a **FastAPI** application. We'll build a simple **ToDo App** from scratch, covering basics to advanced features. The app will include CRUD operations, relationships, queries, transactions, signals, and validators. We'll emphasize **Aerich for migrations** and end with a **production-ready setup**, including shifting to **Neon DB** (serverless PostgreSQL).

This is based on the latest docs (tortoise-orm.readthedocs.io) as of December 31, 2025. Key updates: Improved reverse FK creation, anyio dependency, and Python 3.14 support.

## Prerequisites
- Python 3.10+ (recommended 3.13+ for better async).
- PostgreSQL installed locally (or Docker: `docker run --name postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres`).
- Install dependencies:
  ```bash
  pip install fastapi uvicorn tortoise-orm[asyncpg] aerich pydantic-settings  # pydantic-settings for env vars in prod
  ```
- Create a local database:
  ```sql
  psql -U postgres -c "CREATE DATABASE todo_db;"
  ```

## Project Structure
Create a folder `todo-app` with this structure:
```
todo-app/
├── config.py       # Tortoise config (dev & prod)
├── models.py       # Models with relations, signals, validators
├── schemas.py      # Pydantic schemas for API
├── main.py         # FastAPI app with routes, transactions
├── migrations/     # Aerich will create
├── pyproject.toml  # Aerich config (auto-generated)
└── requirements.txt # Dependencies
```

## Step 1: Configuration (config.py)
This file handles DB connections. Use env vars for production.

```python
# config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgres://postgres:password@localhost:5432/todo_db"  # Default local

    class Config:
        env_file = ".env"  # For production

settings = Settings()

TORTOISE_ORM = {
    "connections": {"default": settings.DATABASE_URL},
    "apps": {
        "models": {
            "models": ["models", "aerich.models"],
            "default_connection": "default",
        }
    },
    "use_tz": True,
    "timezone": "UTC",
}
```

- **Why?** Env vars make it secure (no hardcoded passwords in prod).
- Create `.env` for local: `DATABASE_URL=postgres://postgres:password@localhost:5432/todo_db`

## Step 2: Defining Models (models.py)
We'll create `User` and `Task` models with relationships, signals, and validators.

```python
# models.py
from tortoise.models import Model
from tortoise import fields
from tortoise.signals import pre_save
from tortoise.validators import MinValueValidator, MaxValueValidator
from tortoise.transactions import atomic

class User(Model):
    id = fields.IntField(pk=True)
    username = fields.CharField(max_length=50, unique=True)
    email = fields.CharField(max_length=255, unique=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    # Reverse relation: user.tasks

class Task(Model):
    id = fields.IntField(pk=True)
    title = fields.CharField(max_length=255)
    description = fields.TextField(null=True)
    priority = fields.IntField(default=1, validators=[MinValueValidator(1), MaxValueValidator(5)])
    completed = fields.BooleanField(default=False)
    created_at = fields.DatetimeField(auto_now_add=True)
    user = fields.ForeignKeyField("models.User", related_name="tasks", null=True)  # Optional owner

    @atomic()
    async def mark_complete(self):
        self.completed = True
        await self.save()  # Transaction ensures atomicity

@pre_save(Task)
async def before_task_save(sender, instance, using_db, update_fields):
    if not instance.description:
        instance.description = "No description provided"
```

- **Features**:
  - **Relationships**: FK from Task to User (one-to-many).
  - **Validators**: Priority 1-5 only.
  - **Signals**: Auto-set description if missing.
  - **Transactions**: `mark_complete` is atomic.

## Step 3: Pydantic Schemas (schemas.py)
For API input/output validation.

```python
# schemas.py
from pydantic import BaseModel

class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    priority: int = 1
    user_id: int | None = None

class TaskUpdate(BaseModel):
    completed: bool

class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    priority: int
    completed: bool
    created_at: str
    user_id: int | None

    class Config:
        from_attributes = True  # From Tortoise model
```

## Step 4: FastAPI App with Routes (main.py)
CRUD with advanced queries.

```python
# main.py
from fastapi import FastAPI, HTTPException
from tortoise.contrib.fastapi import register_tortoise
from tortoise.exceptions import DoesNotExist
from config import TORTOISE_ORM
from models import Task, User
from schemas import TaskCreate, TaskUpdate, TaskOut

app = FastAPI(title="ToDo API")

@app.post("/users", response_model=dict)
async def create_user(username: str, email: str):
    user = await User.create(username=username, email=email)
    return {"id": user.id, "username": user.username}

@app.post("/tasks", response_model=TaskOut)
async def create_task(task: TaskCreate):
    user = await User.get_or_none(id=task.user_id) if task.user_id else None
    new_task = await Task.create(title=task.title, description=task.description, priority=task.priority, user=user)
    return TaskOut.from_orm(new_task)

@app.get("/tasks", response_model=list[TaskOut])
async def get_tasks(completed: bool | None = None):
    qs = Task.all().prefetch_related("user")  # Avoid N+1
    if completed is not None:
        qs = qs.filter(completed=completed)
    tasks = await qs.order_by("-created_at")
    return [TaskOut.from_orm(t) for t in tasks]

@app.put("/tasks/{task_id}", response_model=TaskOut)
async def update_task(task_id: int, update: TaskUpdate):
    try:
        task = await Task.get(id=task_id)
        await task.mark_complete() if update.completed else None
        return TaskOut.from_orm(task)
    except DoesNotExist:
        raise HTTPException(404, "Task not found")

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    try:
        task = await Task.get(id=task_id)
        await task.delete()
        return {"message": "Deleted"}
    except DoesNotExist:
        raise HTTPException(404, "Task not found")

register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=True,  # Dev only
    add_exception_handlers=True,
)
```

- **Advanced**: Prefetching, from_orm for Pydantic, atomic method.

## Step 5: In-Depth Aerich Tutorial
Aerich handles migrations like Alembic or Django.

1. **Init Aerich**:
   ```bash
   aerich init -t config.TORTOISE_ORM
   ```

2. **Initial Migration**:
   ```bash
   aerich init-db
   ```
   - Creates tables + Aerich history.

3. **Model Change & Migrate**:
   - Add field to Task: `due_date = fields.DateField(null=True)`
   - Run:
     ```bash
     aerich migrate --name add_due_date
     aerich upgrade
     ```

4. **Advanced Aerich**:
   - Downgrade: `aerich downgrade -v 1`
   - History: `aerich history`
   - Offline: `aerich migrate --offline` (no DB connect)
   - Multi-app: If multiple apps, specify `--app models`

- **Why Aerich?** Tracks schema changes in files (version control), prevents data loss.

## Step 6: Run & Test
```bash
uvicorn main:app --reload
```
- Test at `/docs`.

## Production-Ready Setup
1. **Changes**:
   - `generate_schemas=False`
   - Use env vars.
   - Add logging.

2. **Updated main.py**:
   ```python
   register_tortoise(
       app,
       config=TORTOISE_ORM,
       generate_schemas=False,
       add_exception_handlers=True,
   )
   ```

3. **Neon Shift**:
   - Set `.env`: `DATABASE_URL=postgres://user:pass@ep-xxx.us-east-2.aws.neon.tech/neondb?ssl=require`
   - Run `aerich upgrade` post-change.

4. **Deployment (e.g., Railway)**:
   - Push to Git.
   - Set env vars on platform.
   - Build command: `pip install -r requirements.txt`
   - Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`

This is production-ready: Secure, scalable, migratable. Extend as needed! 😊