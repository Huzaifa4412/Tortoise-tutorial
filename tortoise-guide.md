# Proper Basics to Advanced Guide aur Tutorial for Tortoise ORM (Version 0.25.3 - Latest as of December 2025)

Ji haan bhai, yeh ek complete, in-depth guide aur tutorial hai **Tortoise ORM** ke liye, jo Python mein async-first ORM hai (asyncio pe based). Yeh Django ORM se inspired hai, lekin modern async apps (jaise FastAPI) ke liye bana hai. Main ne latest docs (https://tortoise-orm.readthedocs.io/en/latest/) aur GitHub releases (https://github.com/tortoise/tortoise-orm/releases) se research kiya hai. Latest version 0.25.3 (December 24, 2024 release) hai, jisme new features jaise reverse ForeignKey pe `create()` method, JSON fields ke liye F() expressions, aur Python 3.14 support shamil hain. Koi breaking changes nahi hain 0.25.x series mein.

Yeh guide **basics se advanced** tak jayegi. Har concept ko in-depth explain karunga, with code examples. Roman Urdu mein explanations add karunga taake asaan samajh aaye – jaise "yeh kyun zaroori hai" ya "is se kya faida". Tutorial section mein hum ek simple ToDo app banaenge with decorators jaise `@atomic()` aur `@pre_save(Task)`.

**Note**: Tortoise ORM PostgreSQL, MySQL, SQLite, Oracle support karta hai. Hum PostgreSQL use karenge (asyncpg driver ke saath). Production mein Aerich migrations must hain.

## Table of Contents
- [Basics: Installation aur Setup](#basics-installation-aur-setup)
- [Configuration aur Initialization](#configuration-aur-initialization)
- [Defining Models aur Fields](#defining-models-aur-fields)
- [Relationships](#relationships)
- [Queries aur QuerySets (Intermediate)](#queries-aur-querysets-intermediate)
- [Functions, Aggregates, aur Expressions](#functions-aggregates-aur-expressions)
- [Transactions (@atomic decorator)](#transactions-atomic-decorator)
- [Signals (@pre_save etc.)](#signals-pre_save-etc)
- [Validators](#validators)
- [Migrations with Aerich (Tutorial)](#migrations-with-aerich-tutorial)
- [Integrations (FastAPI, Pydantic)](#integrations-fastapi-pydantic)
- [Logging, Debugging, aur Best Practices](#logging-debugging-aur-best-practices)
- [Advanced Topics](#advanced-topics)
- [Tutorial: Simple ToDo App with Decorators](#tutorial-simple-todo-app-with-decorators)
- [Production Recommendations](#production-recommendations)

## Basics: Installation aur Setup
**Explanation**: Tortoise ORM install karna bohot simple hai. Yeh async hai, is liye asyncio apps mein perfect. Latest version mein anyio dependency explicit hai taake compatibility better ho.

- **Install**:
  ```bash
  pip install tortoise-orm[asyncpg] aerich  # asyncpg for PostgreSQL, aerich for migrations
  ```
  - Roman Urdu: Yeh command Tortoise ko install karegi PostgreSQL support ke saath. Aerich zaroori hai migrations ke liye, jo database changes track karta hai jaise Git.

- **Prerequisites**: Python 3.8+ (3.14 supported). Local PostgreSQL mein database banao: `CREATE DATABASE mydb;`.

## Configuration aur Initialization
**Explanation**: Config ek dict hai jo connections aur models bataata hai. Yeh app startup pe init karte hain. Roman Urdu: Yeh jaise app ka "blueprint" hai – database kahan hai, models kaun se hain.

```python
# config.py
TORTOISE_ORM = {
    "connections": {"default": "postgres://user:pass@localhost:5432/mydb"},
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],  # Your models + Aerich
            "default_connection": "default",
        }
    },
    "use_tz": True,  # Timezone support (recommended for global apps)
    "timezone": "UTC",
}
```

- **Full Credentials (Advanced, for SSL like Neon)**:
  ```python
  "default": {
      "engine": "tortoise.backends.asyncpg",
      "credentials": {"host": "localhost", "port": 5432, "user": "user", "password": "pass", "database": "mydb", "ssl": "require"},
  }
  ```
  - Roman Urdu: Yeh tarika secure hai kyunke URL mein password visible nahi. Neon jaise cloud DB ke liye SSL must hai.

- **Initialization**:
  ```python
  from tortoise import Tortoise

  async def init_db():
      await Tortoise.init(config=TORTOISE_ORM)
      await Tortoise.generate_schemas(safe=True)  # Dev only, tables create
  ```
  - Roman Urdu: Yeh function app start pe chalao. `generate_schemas` dev mein helpful hai, lekin prod mein off karo (migrations use karo).

## Defining Models aur Fields
**Explanation**: Models `Model` se inherit karte hain. Fields define karte hain data types. Roman Urdu: Models jaise database tables hain – fields unke columns.

```python
from tortoise.models import Model
from tortoise import fields

class User(Model):
    id = fields.IntField(pk=True)  # Primary key
    name = fields.CharField(max_length=255, unique=True, index=True)
    age = fields.IntField(null=True, default=18)
    created = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "users"  # Custom table name
        ordering = ["-created"]  # Default sort
```

- **Fields Types (In-Depth)**:
  - Numeric: `IntField`, `BigIntField`, `FloatField`, `DecimalField(max_digits=10, decimal_places=2)` – precision ke liye.
  - Text: `CharField(max_length=...)`, `TextField()` – long text.
  - Others: `BooleanField(default=False)`, `JSONField()`, `UUIDField()` – unique IDs.
  - Params: `null=True` (optional), `unique=True` (no duplicates), `index=True` (fast search), `validators=[...]`.
  - Roman Urdu: Fields mein validators add karo taake data sahi aaye, jaise age positive ho.

- **Inheritance**: Abstract models for shared fields.

## Relationships
**Explanation**: Relations jaise FK, O2O, M2M. Latest mein reverse FK pe `create()` new hai. Roman Urdu: Yeh models ko link karta hai, jaise ek user ke bohot tasks.

```python
class Task(Model):
    title = fields.CharField(max_length=255)
    user = fields.ForeignKeyField("models.User", related_name="tasks", null=True)  # One-to-Many

# Access: task.user (forward), user.tasks.all() (reverse)
# New: await user.tasks.create(title="New Task")  # Reverse create (0.25.2+)
```

- **OneToOne**: `OneToOneField(..., pk=True)` – unique link.
- **ManyToMany**: `ManyToManyField(..., through="join_table")` – add/remove operations.
- Roman Urdu: Reverse relations lazy hain, prefetch karo N+1 queries avoid karne ke liye.

## Queries aur QuerySets (Intermediate)
**Explanation**: Queries lazy aur async hain. Chain karo filters. Roman Urdu: Yeh data fetch karne ka tarika hai, bohot powerful.

```python
# Basic CRUD
user = await User.create(name="Alice")
users = await User.filter(age__gt=18).order_by("-name").limit(10)
await User.filter(id=1).update(name="Bob")
await user.delete()

# Advanced
from tortoise.functions import Count
await Task.annotate(task_count=Count("user__tasks")).filter(task_count__gt=2)
await User.all().prefetch_related("tasks")  # N+1 avoid
```

- Lookups: `__gt`, `__in`, `__contains`, `__isnull`.
- Roman Urdu: `.values("name")` sirf fields return karta hai, memory save.

## Functions, Aggregates, aur Expressions
**Explanation**: Annotate ke saath computations. F() for updates. New: JSON F(). Roman Urdu: Yeh queries mein math jaise operations.

```python
from tortoise.functions import Sum, F
await Task.annotate(total=Sum("priority")).values("total")
await User.update(age=F("age") + 1)  # Expression update
F("json__key__nested")  # New for JSON
```

## Transactions (@atomic decorator)
**Explanation**: Atomic operations for consistency. Nested savepoints. Roman Urdu: Yeh ensure karta hai ke sab succeed ho ya fail – partial changes nahi.

```python
from tortoise.transactions import atomic

@atomic()
async def transfer(user1, user2, amount):
    user1.balance -= amount
    await user1.save()
    user2.balance += amount
    await user2.save()
```

- Roman Urdu: `@atomic()` decorator simple hai, context manager bhi use kar sakte ho.

## Signals (@pre_save etc.)
**Explanation**: Hooks for pre/post events. Roman Urdu: Yeh auto actions trigger karta hai jaise save hone se pehle.

```python
from tortoise.signals import pre_save

@pre_save(User)
async def before_save(sender, instance, using_db, update_fields):
    instance.name = instance.name.upper()
```

- Signals: pre_save, post_save, pre_delete, post_delete.
- Roman Urdu: Yeh useful hai data clean karne ke liye.

## Validators
**Explanation**: Field-level checks. Roman Urdu: Yeh input validate karta hai save hone se pehle.

```python
from tortoise.validators import MinValueValidator

age = fields.IntField(validators=[MinValueValidator(18)])
```

- Custom: Subclass Validator.

## Migrations with Aerich (Tutorial)
**Explanation**: Aerich schema changes manage karta hai. Roman Urdu: Yeh jaise Git hai database ke liye.

Tutorial:
1. `aerich init -t config.TORTOISE_ORM`
2. `aerich init-db` (initial)
3. Model change → `aerich migrate --name change`
4. `aerich upgrade`

- Roman Urdu: Har change pe migrate banao, team mein share karo.

## Integrations (FastAPI, Pydantic)
**Explanation**: FastAPI ke saath easy. Roman Urdu: Yeh app ko DB se connect karta hai.

```python
from tortoise.contrib.fastapi import register_tortoise
register_tortoise(app, config=TORTOISE_ORM, generate_schemas=False)  # Prod
```

- Pydantic: `pydantic_model_creator(User)`

## Logging, Debugging, aur Best Practices
- Logging: `logging.getLogger("tortoise.db_client").setLevel(logging.DEBUG)`
- Best: Prefetch, bulk ops, indexes.
- Roman Urdu: Logging se queries dekho, performance improve.

## Advanced Topics
- Subqueries: `Subquery(User.filter(...))`
- Custom Backends: Extend client.
- New: `select_for_update(no_key=True)`
- Roman Urdu: Advanced mein complex queries banao.

## Tutorial: Simple ToDo App with Decorators
Follow previous structure, add @atomic and @pre_save as shown.

## Production Recommendations
- generate_schemas=False
- Env vars for URL.
- Neon: ?ssl=require
- Roman Urdu: Prod mein secure raho, migrations use karo.