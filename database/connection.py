"""MySQL connector and transaction helpers."""
from __future__ import annotations
from contextlib import contextmanager
from typing import Iterator
import mysql.connector
from mysql.connector import MySQLConnection
from config.database import DatabaseConfig

def connect(*, test: bool = False) -> MySQLConnection:
    config = DatabaseConfig.from_env(test=test)
    connection = mysql.connector.connect(
        host=config.host, port=config.port, database=config.database,
        user=config.user, password=config.password, charset="utf8mb4",
        collation="utf8mb4_0900_ai_ci", autocommit=False,
    )
    cursor = connection.cursor()
    try:
        cursor.execute("SET time_zone = '+00:00'")
    finally:
        cursor.close()
    return connection

@contextmanager
def transaction(connection: MySQLConnection) -> Iterator[MySQLConnection]:
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
