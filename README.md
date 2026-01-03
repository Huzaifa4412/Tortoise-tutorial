# Complete In-Depth Guide to Tortoise ORM: From Basic to Advanced (Version 0.25.3)

Tortoise ORM is a modern, asyncio-first Object Relational Mapper (ORM) for Python, heavily inspired by Django's ORM. It emphasizes clean syntax, type safety, and high performance for asynchronous applications. As of December 31, 2025, the latest stable version is **0.25.3** (released on December 21, 2025). This guide incorporates the most recent updates from the official documentation (https://tortoise-orm.readthedocs.io/en/latest/) and GitHub repository (https://github.com/tortoise/tortoise-orm), including features like creation via reverse ForeignKey relations, improved subquery grouping, migration to `uv` for dependencies, explicit `anyio` dependency, and CI upgrades.

This guide covers everything from installation to advanced topics, with code examples primarily for PostgreSQL (using `asyncpg`). It's designed for developers building async apps, such as those with FastAPI.

## Table of Contents
- [Installation](#installation)
- [Configuration and Initialization](#configuration-and-initialization)
- [Defining Models](#defining-models)
- [Fields and Metadata](#fields-and-metadata)
- [Relationships](#relationships)
- [Queries and QuerySets](#queries-and-querysets)
- [Functions and Aggregates](#functions-and-aggregates)
- [Migrations with Aerich](#migrations-with-aerich)
- [Transactions](#transactions)
- [Signals](#signals)
- [Validators](#validators)
- [Logging and Debugging](#logging-and-debugging)
- [Integrations (FastAPI, Pydantic)](#integrations-fastapi-pydantic)
- [Best Practices and Performance Tips](#best-practices-and-performance-tips)
- [Advanced Topics](#advanced-topics)
- [Troubleshooting Common Issues](#troubleshooting-common-issues)
- [What's New in 0.25.3](#whats-new-in-0253)
- [Resources](#resources)

## Installation

Install Tortoise ORM via pip. For PostgreSQL, include the `asyncpg` driver. Aerich is required for migrations.

```bash
pip install tortoise-orm[asyncpg] aerich
```

- **Extras**: `[asyncpg]` for PostgreSQL, `[aiomysql]` for MySQL, `[aiosqlite]` for SQLite, `[oracledb]` for Oracle.
- **Latest Version Check**: As of Dec 31, 2025, confirm with `pip install --upgrade tortoise-orm`.
- **Dependencies**: Now explicitly includes `anyio` (added in 0.25.3 for better compatibility).
- **Environment**: Python 3.8+ (full support up to 3.14 in 0.25.3).

For production, use a virtual environment (e.g., `venv` or `uv` – Tortoise migrated to `uv` internally for faster deps).

## Configuration and Initialization

Tortoise uses a config dict for connections and apps. Define it in a file like `config.py`.

### Basic Config
```python
# config.py
TORTOISE_ORM = {
    "connections": {
        "default": "postgres://user:password@localhost:5432/mydb",
    },
    "apps": {
        "models": {
            "models": ["app.models", "aerich.models"],  # Your models module + Aerich
            "default_connection": "default",
        }
    },
    "use_tz": True,  # Enable timezone-aware datetimes (recommended)
    "timezone": "UTC",
}
```

- **DB URL Format**: Use `postgres://` for PostgreSQL (not `postgresql://`).
- **Full Credentials (Alternative)**: For more control, especially with SSL (e.g., Neon):
  ```python
  "default": {
      "engine": "tortoise.backends.asyncpg",
      "credentials": {
          "host": "localhost",
          "port": 5432,
          "user": "user",
          "password": "password",
          "database": "mydb",
          "ssl": True,  # Or "require" for hosted DBs like Neon
      }
  }
  ```
- **Multiple Connections**: Add more keys under `"connections"`.
- **Timezone**: Set `use_tz=True` for aware datetimes; use `tortoise.timezone.is_aware(dt)` helpers.

### Initialization
Initialize at app startup:
```python
from tortoise import Tortoise

async def init_db():
    await Tortoise.init(config=TORTOISE_ORM)
    await Tortoise.generate_schemas(safe=True)  # Dev only: Create tables if missing
```

- **Shutdown**: `await Tortoise.close_connections()`.
- **Schema Generation**: Use in dev; for prod, rely on Aerich migrations.

For hosted DBs like Neon, append `?ssl=require` to URL or set `"ssl": "require"`.

## Defining Models

Models inherit from `Model`. Define fields and meta options.

### Basic Model
```python
from tortoise.models import Model
from tortoise import fields

class User(Model):
    id = fields.IntField(primary_key=True)
    name = fields.CharField(max_length=255, index=True)
    email = fields.CharField(max_length=255, unique=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    is_active = fields.BooleanField(default=True)

    class Meta:
        table = "users_custom"  # Custom table name
        ordering = ["-created_at"]
        unique_together = (("name", "email"),)
        abstract = False  # For inheritance

    async def custom_method(self):
        return f"User {self.name}"
```

- **Primary Key**: Auto-added if missing (`id = IntField(pk=True)`).
- **Inheritance**: Use `abstract=True` for base classes.
- **Managers**: Custom querysets via `class Meta: manager = CustomManager()`.

## Fields and Metadata

Tortoise supports a wide range of fields with params like `null=True`, `default=value`, `unique=True`, `index=True`, `description="SQL comment"`.

### Common Fields
- Numeric: `IntField()`, `SmallIntField()`, `BigIntField()`, `FloatField()`, `DecimalField(max_digits=10, decimal_places=2)`.
- Text: `CharField(max_length=...)`, `TextField()`.
- Boolean: `BooleanField()`.
- Date/Time: `DateField()`, `DatetimeField(auto_now=True)`, `TimeField()`, `TimeDeltaField()`.
- Other: `JSONField(encoder=json.dumps)`, `UUIDField()`, `BinaryField()`.
- Enums: `IntEnumField(enum_type=MyEnum)`, `CharEnumField()`.

### Custom Fields
Subclass `Field` for custom behavior, e.g., validators or converters.

## Relationships

Supports FK, O2O, M2M with lazy loading and prefetching.

### ForeignKey (One-to-Many)
```python
class Post(Model):
    id = fields.IntField(pk=True)
    title = fields.CharField(max_length=255)
    user = fields.ForeignKeyField("models.User", related_name="posts", null=True)  # Optional FK

# Access: post.user, user.posts (ReverseRelation[Post])
```

- **New in 0.25.x**: `user.posts.create(title="New Post")` for reverse creation.

### OneToOne
```python
class Profile(Model):
    bio = fields.TextField()
    user = fields.OneToOneField("models.User", related_name="profile", pk=True)
```

### ManyToMany
```python
class Tag(Model):
    name = fields.CharField(max_length=50)

class Post(Model):
    tags = fields.ManyToManyField("models.Tag", related_name="posts", through="post_tags")
```

- Operations: `post.tags.add(tag)`, `post.tags.remove(tag)`, `post.tags.clear()`.

Use type hints: `from tortoise.queryset import ReverseRelation, ManyToManyRelation`.

## Queries and QuerySets

Queries are async and lazy. Chain methods for filtering.

### CRUD Operations
```python
# Create
user = await User.create(name="Alice")

# Read
users = await User.all()
user = await User.get_or_none(id=1)
exists = await User.filter(id=1).exists()

# Update
await user.save(update_fields=["name"])
await User.filter(id=1).update(name="Bob")  # Bulk

# Delete
await user.delete()
await User.filter(is_active=False).delete()  # Bulk
```

- **get_or_create**: `obj, created = await User.get_or_create(defaults={"name": "New"})`
- **bulk_create**: `await User.bulk_create([User(...), ...], batch_size=100)`
- **bulk_update**: `await User.bulk_update(users, fields=["name"])`

### Filtering
```python
await User.filter(name__icontains="ali", created_at__year=2025, email__in=["a@b.com"])
await Post.filter(user__email="alice@example.com")  # Related lookup
```

Lookups: `__exact`, `__gt`, `__lte`, `__contains`, `__startswith`, `__isnull`, `__range`, etc.

### Advanced Querying
- Ordering/Limiting: `order_by("name", "-id").limit(10).offset(20)`
- Values: `.values("id", "name")` or `.values_list("id", flat=True)`
- Distinct: `.distinct()`
- Raw SQL: `await User.raw("SELECT * FROM users WHERE id > ?", [10])`

### Prefetching (N+1 Avoidance)
```python
from tortoise.query_utils import Prefetch

users = await User.all().prefetch_related(Prefetch("posts", queryset=Post.filter(active=True), to_attr="active_posts"))
```

- Joins: `select_related("user")` for FK/O2O.

### Locking
```python
await User.filter(id=1).select_for_update(nowait=True, skip_locked=True, of=["balance"]).get()
```

- New in 0.25.x: `no_key=True` for keyshare locking.

## Functions and Aggregates

Annotate querysets with computations.

### Functions
```python
from tortoise.functions import Lower, Count, Sum, F

await User.annotate(lower_name=Lower("name")).values("lower_name")
await Post.annotate(tag_count=Count("tags")).filter(tag_count__gt=5)
```

- Others: `Upper`, `Concat`, `Coalesce`, `Trim`, `Length`, `Rand()` (DB-specific).
- **F Expressions**: `await User.update(balance=F("balance") + 100)`
- New: Nested JSON fields in `F()` (e.g., `F("json__key__subkey")`).

### Aggregates
```python
stats = await Post.aggregate(total=Sum("views"), avg=Avg("views"))
```

- Others: `Max`, `Min`, `StdDev`.

## Migrations with Aerich

Aerich manages schema changes.

### Setup
Add `"aerich.models"` to models list.

```bash
aerich init -t config.TORTOISE_ORM  # Creates aerich.ini and migrations/
aerich init-db  # Initial schema
```

### Usage
- Migrate: `aerich migrate --name add_field` (generates file)
- Apply: `aerich upgrade`
- Downgrade: `aerich downgrade -v 1`
- History: `aerich history`
- Heads: `aerich heads` (for branches)

Handle renames manually during migrate.

## Transactions

For atomicity.

### Decorator
```python
from tortoise.transactions import atomic

@atomic()
async def transfer():
    ...
```

### Context
```python
async with in_transaction("default"):
    ...
```

- Nested: Uses savepoints.
- Isolation Levels: Set via `connection_name` params.

## Signals

Pre/post hooks.

```python
from tortoise.signals import pre_save

@pre_save(User)
async def before_save(sender, instance, using_db, update_fields):
    instance.name = instance.name.upper()
```

Signals: `pre_save`, `post_save`, `pre_delete`, `post_delete`.

## Validators

Field-level validation.

### Built-in
```python
from tortoise.validators import MinValueValidator

age = fields.IntField(validators=[MinValueValidator(18)])
```

- Others: `MaxValueValidator`, `Min/MaxLengthValidator`, `RegexValidator`.

### Custom
Subclass `Validator` or use functions.

## Logging and Debugging

```python
import logging

logging.getLogger("tortoise.db_client").setLevel(logging.DEBUG)
```

- SQL: Use `.sql()` on querysets.
- Explain: `.explain()` for query plans.
- Pygments: For colored SQL output.

## Integrations (FastAPI, Pydantic)

### FastAPI
```python
from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

app = FastAPI()
register_tortoise(app, config=TORTOISE_ORM, generate_schemas=True)
```

### Pydantic
```python
from tortoise.contrib.pydantic import pydantic_model_creator

UserPydantic = pydantic_model_creator(User, exclude_readonly=True)
user_dict = await UserPydantic.from_tortoise_orm(user)
```

## Best Practices and Performance Tips

- **Performance**: Prefetch relations; use `only(fields)` for partial loads; bulk ops for large datasets.
- **Testing**: Use `tortoise.contrib.test.TestCase` for isolated DB.
- **Security**: Validate inputs; use transactions for critical ops.
- **Scalability**: Pool connections; monitor with logging.
- **Avoid**: Direct `_id` access; prefer relations.

Keep data small; use indexes wisely.

## Advanced Topics

- **Custom Backends**: Extend `BaseDBAsyncClient`.
- **Subqueries**: `Subquery(User.filter(...).values("id"))`
- **JSON/Array Queries**: PostgreSQL-specific: `filter(json__key__contains=val)`
- **Expressions**: Complex with `Q` (AND/OR/NOT): `Q(name="Alice") | Q(email__endswith=".com")`
- **Custom Executors**: For specialized DB ops.
- **Offline Mode**: Aerich `--offline` for migration files without DB.

## Troubleshooting Common Issues

- **Connection Errors**: Check URL scheme (`postgres://`); ensure DB exists; add `?ssl=require` for Neon.
- **Module Not Found**: Ensure models module exists and is listed correctly.
- **SSL Issues**: Use `"ssl": "require"` in credentials.
- **Migrations Fail**: Run `aerich heads`; resolve conflicts.
- **N+1 Queries**: Always prefetch.
- **Debug**: Enable logging; use `.explain()`.

For Neon: Use pooled connections; expect cold starts.

## What's New in 0.25.3

- Bug fixes: Grouping in subqueries.
- Features: Reverse FK creation (e.g., `parent.children.create()`).
- Deps: Explicit `anyio`; migrated to `uv` and `ruff`.
- CI: Upgraded actions.
- No breaking changes; Python 3.14 support.

Check GitHub for full changelog.

## Resources

- Official Docs: https://tortoise-orm.readthedocs.io/en/latest/
- GitHub: https://github.com/tortoise/tortoise-orm
- Aerich Docs: https://github.com/tortoise/aerich
- Community: Discord/Stack Overflow tags: `tortoise-orm`

This guide is comprehensive for v0.25.3. Update via pip for future versions!