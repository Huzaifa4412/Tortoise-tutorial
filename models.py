from tortoise.models import Model
from tortoise import fields
from tortoise.signals import pre_save


class Todo(Model):
    id = fields.IntField(pk=True)  # Primary Key - pk
    title = fields.CharField(max_length=255)
    description = fields.CharField(max_length=255, unique=True)
    isCompleted = fields.BooleanField(default=False)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    def __str__(self):
        return self.title
    
