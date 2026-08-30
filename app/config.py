import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./online_cinema.sqlite3",
    )
    docs_username: str = os.getenv("DOCS_USERNAME", "admin")
    docs_password: str = os.getenv("DOCS_PASSWORD", "change-me")


settings = Settings()

