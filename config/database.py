"""MySQL connection configuration from environment variables."""
from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    database: str
    user: str
    password: str

    @classmethod
    def from_env(cls, *, test: bool = False) -> "DatabaseConfig":
        load_dotenv()
        prefix = "TEST_DB_" if test else "DB_"
        values = {
            "host": os.getenv(prefix + "HOST", os.getenv("DB_HOST", "127.0.0.1")),
            "port": os.getenv(prefix + "PORT", os.getenv("DB_PORT", "3306")),
            "database": os.getenv(prefix + "NAME", os.getenv("DB_NAME", "ai_matchmaking")),
            "user": os.getenv(prefix + "USER", os.getenv("DB_USER", "root")),
            "password": os.getenv(prefix + "PASSWORD", os.getenv("DB_PASSWORD", "")),
        }
        try:
            values["port"] = int(values["port"])
        except (TypeError, ValueError) as exc:
            raise ValueError("DB_PORT must be an integer") from exc
        if not values["database"] or not values["user"]:
            raise ValueError("DB_NAME and DB_USER must be configured")
        return cls(**values)
