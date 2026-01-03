Bhai, Tortoise ORM mein **decorators** bohot powerful tools hain jo code ko clean aur safe banate hain. Main yeh decorators hain jo commonly use hote hain: **`@atomic()`** (transactions ke liye) aur **signals decorators** jaise **`@pre_save`**, **`@post_save`**, **`@pre_delete`**, **`@post_delete`**.

Yeh decorators directly models ya functions pe lagate hain taake automatic behavior add ho jaye. Main har ek ko **beginner-friendly** tarike se explain karunga: kya hai, kyun use karte hain, real-life use case kya hai, aur code example ke saath (ToDo app ke context mein).

### 1. `@atomic()` Decorator (Transactions ke Liye)
**Kya Hai?**  
Yeh decorator ek function ko **atomic** bana deta hai, matlab function ke andar jo bhi database operations (save, update, delete) hongi, woh **sab succeed hongi ya sab fail** – beech mein partial changes nahi rahenge.

**Kyun Use Karte Hain?**  
Database consistency ke liye critical hai. Agar ek operation fail ho jaye, to poora rollback ho jaye taake data corrupt na ho. Nested (andar ek aur atomic) hone pe savepoints use karta hai – inner fail hone pe sirf inner rollback.

**Real-Life Use Case**:  
Bank app mein paisa transfer – ek account se deduct aur doosre mein add. Agar deduct ho jaye lekin add fail, to paisa gayab ho jayega! Atomic is se prevent karta hai.

**ToDo App Example**:
```python
from tortoise.transactions import atomic
from models import User, Task

@atomic()  # Poora function atomic
async def create_task_and_update_user(user_id: int, task_title: str):
    user = await User.get(id=user_id)
    
    # New task create
    await Task.create(title=task_title, user=user)
    
    # User ke tasks count increase (assume field hai)
    user.task_count += 1
    await user.save()
    
    # Agar yahan error aye, to task create bhi rollback ho jayega!
```

Roman Urdu: Yeh decorator lagao function pe – andar multiple saves hon, sab ek transaction mein. Fail hone pe Tortoise automatically rollback kar deta hai.

### 2. Signals Decorators: `@pre_save`, `@post_save`, `@pre_delete`, `@post_delete`
**Kya Hain?**  
Yeh **hooks** hain jo model instance save/delete hone se pehle ya baad mein automatically trigger hote hain. Decorator se directly model pe laga sakte ho.

- `@pre_save(Model)`: Save hone se **pehla** chalta hai.
- `@post_save(Model)`: Save hone ke **baad**.
- `@pre_delete(Model)`: Delete hone se **pehla**.
- `@post_delete(Model)`: Delete hone ke **baad**.

**Kyun Use Karte Hain?**  
Manual har jagah code likhne ki zaroorat nahi – automatic behavior add karo jaise data cleaning, logging, related models update.

**Real-Life Use Cases**:
- **pre_save**: Data clean karna (strip spaces, uppercase), default values set, validation extra.
- **post_save**: Related actions jaise email send, cache clear, search index update.
- **pre_delete**: Prevent delete agar conditions (jaise user ke tasks hon).
- **post_delete**: Cleanup jaise files delete, notifications.

**ToDo App Examples**:
```python
from tortoise.signals import pre_save, post_save, pre_delete

@pre_save(Task)  # Task save hone se pehle
async def clean_task_title(sender, instance: Task, using_db, update_fields):
    # Title clean karo (extra spaces remove)
    if instance.title:
        instance.title = instance.title.strip().title()  # First letter capital
        
    # Agar description empty, default daalo
    if not instance.description:
        instance.description = "No description"

@post_save(Task)  # Save hone ke baad
async def log_task_creation(sender, instance: Task, created: bool, using_db, update_fields):
    if created:  # Sirf new create pe
        print(f"New task created: {instance.title} by user {instance.user_id}")

@pre_delete(Task)
async def prevent_delete_completed(sender, instance: Task, using_db):
    if instance.completed:
        raise Exception("Completed tasks cannot be deleted!")  # Delete rok do

@post_delete(User)
async def cleanup_user_tasks(sender, instance: User, using_db):
    # User delete hone ke baad uske tasks delete
    await Task.filter(user=instance).delete()
```

Roman Urdu: `@pre_save(Task)` lagao – har Task save hone se pehle yeh function chalega. `instance` current object hai jise modify kar sakte ho. `created=True` new object ke liye.

### Other Decorators in Tortoise?
Tortoise mein main decorators yeh hi hain (@atomic aur signals wale). Koi aur built-in decorators nahi jaise @cached ya @queryset. Custom bana sakte ho, lekin yeh core hain.

### Summary: Kab Kaunsa Use Karo?
- **@atomic()**: Multiple DB operations jo ek saath hone chahiye (consistency ke liye).
- **@pre_save / post_save**: Automatic data modification ya side effects save ke around.
- **@pre_delete / post_delete**: Delete control ya cleanup.

Yeh decorators code ko bohot clean banate hain – manual checks har route mein nahi likhne padte. Practice karo ToDo app mein laga ke – master ho jayega! Agar example run karne mein issue aye to batao. 😊