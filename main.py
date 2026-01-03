from tortoise.models import Model
from tortoise import fields


class User(Model):
    id = fields.IntField(pk=True)
    username = fields.CharField(max_length=20, unique=True)
    email = fields.CharField(max_length=200, unique=True)
    password = fields.CharField(max_length=100)
    is_verified = fields.BooleanField(default=False)
    join_date = fields.DatetimeField(auto_now_add=True)



def main():
    print("Hello from prisma-python!")


if __name__ == "__main__":
    main()
