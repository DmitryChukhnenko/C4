"""Создание SQLite ХД и загрузка подготовленных данных."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


LOAD_ORDER = (
    "dim_date",
    "dim_product",
    "dim_customer",
    "dim_channel",
    "dim_store",
    "fact_sales",
    "fact_stock",
    "fact_reviews",
    "fact_service_tickets",
)


def create_database(db_path: Path, schema_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        schema_sql = schema_path.read_text(encoding="utf-8")
        connection.executescript(schema_sql)
        connection.commit()


def to_sqlite_value(value: Any) -> Any:
    if isinstance(value, bool):
        return int(value)
    return value


def insert_rows(connection: sqlite3.Connection, table_name: str, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return

    columns = list(rows[0].keys())
    placeholders = ", ".join("?" for _ in columns)
    column_sql = ", ".join(columns)
    sql = f"INSERT INTO {table_name} ({column_sql}) VALUES ({placeholders})"
    values = [
        tuple(to_sqlite_value(row[column]) for column in columns)
        for row in rows
    ]
    connection.executemany(sql, values)


def load_all(db_path: Path, schema_path: Path, transformed: dict[str, list[dict[str, Any]]]) -> None:
    create_database(db_path, schema_path)

    with sqlite3.connect(db_path) as connection:
        for table_name in LOAD_ORDER:
            insert_rows(connection, table_name, transformed[table_name])
        connection.commit()
