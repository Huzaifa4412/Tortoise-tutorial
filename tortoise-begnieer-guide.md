# Beginner-Friendly Tutorial: Mastering Tortoise ORM from Scratch (Latest Version 0.25.3 - December 2025)

Ji haan bhai, samajh gaya – pehli baar hai to main bohot simple aur step-by-step tutorial banaunga. Yeh **beginner-friendly** hoga, har concept ko **in-depth explain karunga**: kya hai, kyun use karte hain, use case kya hai, aur code example ke saath. Roman Urdu mein explanations add karunga taake asaan samajh aaye – jaise "yeh cheez kyun zaroori hai" ya "is ka real life use kya hai". Hum ek running example use karenge: ek simple **ToDo App** banaenge, jo users aur tasks handle kare. Yeh tutorial Tortoise ORM ko **master** karne ke liye hai, basics se advanced tak.

**Important Notes**:
- Tortoise ORM ek **async ORM** hai (asyncio pe based), jo Node.js ke Prisma ya Django ORM jaisa hai, lekin Python ke liye. Yeh databases (PostgreSQL, MySQL, SQLite) se baat karta hai without blocking.
- Latest version (0.25.3) mein new features jaise reverse relations pe direct create karna.
- Prerequisites: Python 3.10+, PostgreSQL local mein install (ya Docker). Install: `pip install tortoise-orm[asyncpg] aerich fastapi uvicorn`.
- Project setup: Ek folder banao `tortoise-tutorial`, usme files banao jaise main bataunga.

Yeh tutorial **structured** hai: Har section ek concept cover karega, with explanation, why/use case, code example, aur ToDo app mein apply karne ka tarika.

## Section 1: Basics - Installation aur Setup
**Concept Explanation**: Tortoise ORM install karna aur basic setup. Yeh ORM database se connect karta hai aur models define karne deta hai. Roman Urdu: Yeh jaise ek bridge hai Python code aur database ke beech – bina SQL likhe data save/read kar sakte ho.

**Why Use? Use Case**: Manual SQL queries likhna error-prone hai, Tortoise type-safe aur easy banata hai. Use case: Web apps mein user data store karna.

**Example**:
1. Install:
   ```bash
   pip install tortoise-orm[asyncpg] aerich  # asyncpg PostgreSQL ke liye, aerich migrations ke liye
   ```

2. Config file banao (`config.py`):
   ```python
   TORTOISE_ORM = {
       "connections": {"default": "postgres://postgres:password@localhost:5432/todo_db"},  # Apna DB URL daalo
       "apps": {"models": {"models": ["models"], "default_connection": "default"}},
       "use_tz": False,
   }
   ```
   - Roman Urdu: "connections" bataata hai DB kahan hai. "apps" models ka group hai.

3. Init karo (app mein):
   ```python
   from tortoise import Tortoise

   async def init_db():
       await Tortoise.init(config=TORTOISE_ORM)
       await Tortoise.generate_schemas()  # Pehli baar tables banao
   ```

**ToDo App Apply**: Local PostgreSQL mein `todo_db` banao, config use karo.

## Section 2: Defining Models aur Fields
**Concept Explanation**: Models database tables represent karte hain. Fields columns hain with types. Roman Urdu: Jaise ek blueprint – model define karo, Tortoise table bana dega.

**Why Use? Use Case**: Data structure define karne ke liye. Use case: User model mein name, email store karna.

**Example**:
```python
# models.py
from tortoise.models import Model
from tortoise import fields

class User(Model):
    id = fields.IntField(pk=True)  # Primary key, auto increment
    name = fields.CharField(max_length=50)  # String field
    age = fields.IntField(null=True)  # Optional integer
    created_at = fields.DatetimeField(auto_now_add=True)  # Auto timestamp

    class Meta:
        table = "users"  # Custom table name (optional)
```
- Fields: CharField (text), IntField (number), BooleanField (true/false), JSONField (dicts), etc.
- Params: null=True (optional), unique=True (no duplicates), default=value.
- Roman Urdu: pk=True matlab yeh unique ID hai. auto_now_add=True pehli baar save hone pe time set karta hai.

**ToDo App Apply**: Ek Task model add karo:
```python
class Task(Model):
    title = fields.CharField(max_length=100)
    completed = fields.BooleanField(default=False)
```

## Section 3: Relationships (FK, O2O, M2M)
**Concept Explanation**: Models ko link karo. ForeignKey (one-to-many), OneToOne, ManyToMany. Roman Urdu: Jaise ek user ke bohot tasks – yeh link banata hai.

**Why Use? Use Case**: Data duplication avoid. Use case: Blog post aur comments.

**Example**:
```python
class Task(Model):
    user = fields.ForeignKeyField("models.User", related_name="tasks")  # FK: Task belongs to User

# Access: task.user (forward), user.tasks.all() (reverse)
await user.tasks.create(title="New Task")  # New in 0.25: Reverse create
```

- OneToOne: Unique link.
- ManyToMany: Tags on posts.
- Roman Urdu: related_name reverse access deta hai. null=True optional bana deta hai.

**ToDo App Apply**: Task mein user FK add karo – ek user ke multiple tasks.

## Section 4: Queries aur CRUD Operations
**Concept Explanation**: Data create, read, update, delete. Queries lazy hain (execute on await). Roman Urdu: Yeh data fetch/update ka main tarika hai.

**Why Use? Use Case**: Database se info nikaalna. Use case: All incomplete tasks list karna.

**Example**:
```python
# Create
user = await User.create(name="Alice", age=25)

# Read
users = await User.all()  # All records
user = await User.get(id=1)  # Single
filtered = await User.filter(age__gt=20).order_by("-name")  # Filter & sort

# Update
user.age = 26
await user.save()

# Delete
await user.delete()
```

- Filters: __gt (greater than), __in (list mein), __contains (string search).
- Roman Urdu: .filter jaise SQL WHERE hai. .get_or_none error avoid karta hai agar nahi mila.

**ToDo App Apply**: Tasks list karo with filter(completed=False).

## Section 5: Advanced Queries (Prefetch, Annotate)
**Concept Explanation**: Complex queries with joins, counts. Roman Urdu: Yeh performance improve karta hai.

**Why Use? Use Case**: N+1 queries avoid (slowdown). Use case: User ke tasks count karna.

**Example**:
```python
from tortoise.functions import Count

users = await User.all().prefetch_related("tasks")  # Preload relations
annotated = await User.annotate(task_count=Count("tasks")).filter(task_count__gt=0)
```

- Roman Urdu: prefetch_related bohot queries se bachata hai.

**ToDo App Apply**: Users with task counts.

## Section 6: Transactions (@atomic)
**Concept Explanation**: Atomic ops – all or nothing. Roman Urdu: Yeh ensure karta hai ke multiple changes ek saath hon ya na hon.

**Why Use? Use Case**: Bank transfer – deduct/add fail na ho. Use case: Task create aur user update.

**Example**:
```python
from tortoise.transactions import atomic

@atomic()
async def create_task_with_user(user_id, title):
    user = await User.get(id=user_id)
    task = await Task.create(title=title, user=user)
    user.task_count += 1  # Assume field
    await user.save()
```

- Roman Urdu: @atomic decorator simple hai – function ke andar sab atomic.

**ToDo App Apply**: New task create with transaction.

## Section 7: Signals (@pre_save etc.)
**Concept Explanation**: Hooks for events like save/delete. Roman Urdu: Yeh auto actions trigger karta hai.

**Why Use? Use Case**: Save hone se pehle data clean. Use case: Timestamp update.

**Example**:
```python
from tortoise.signals import pre_save

@pre_save(Task)
async def before_save_task(sender, instance, using_db, update_fields):
    instance.title = instance.title.strip()  # Clean
```

- Roman Urdu: Yeh model-specific hai, global bhi register kar sakte ho.

**ToDo App Apply**: Task save se pehle description add if missing.

## Section 8: Validators
**Concept Explanation**: Field checks before save. Roman Urdu: Yeh bad data se bachata hai.

**Why Use? Use Case**: Age positive ho. Use case: Priority 1-5.

**Example**:
```python
from tortoise.validators import MinValueValidator

priority = fields.IntField(validators=[MinValueValidator(1)])
```

**ToDo App Apply**: Task priority validate.

## Section 9: Migrations with Aerich
**Concept Explanation**: Schema changes track. Roman Urdu: Yeh DB updates safe banata hai.

**Why Use? Use Case**: Field add without data loss.

**Tutorial Example**:
1. `aerich init -t config.TORTOISE_ORM`
2. `aerich init-db`
3. Change model → `aerich migrate --name add_field`
4. `aerich upgrade`

## Section 10: Integrations aur Production
**Explanation**: FastAPI ke saath use. Roman Urdu: Yeh real apps mein integrate karta hai.

**Example**: register_tortoise(app, config=TORTOISE_ORM, generate_schemas=False)

**Production**: generate_schemas off, env vars use.

Ab practice karo bhai – code copy kar ke run karo. Master ho jayega! 😊