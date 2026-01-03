import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgres://user:password@host:port/database")

settings = Settings()


TORTOISE_ORM = {
    "connections": {
        "default": settings.DATABASE_URL
    },
    "apps": {
        "models": {  # Yeh app name usually "models" rakhte hain
            "models": ["models", "aerich.models"],  # "models" yahan tumhare models.py ka module hai
            "default_connection": "default",
        }
    },
    "use_tz": False,
    "timezone": "UTC",
}