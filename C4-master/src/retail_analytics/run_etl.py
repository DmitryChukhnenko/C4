"""Запуск полного учебного ETL-процесса."""

from __future__ import annotations

from pathlib import Path

from analytics import build_report
from extract import extract_all
from load import load_all
from transform import transform


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
SCHEMA_PATH = ROOT_DIR / "sql" / "dwh_schema.sql"
OUTPUT_DIR = ROOT_DIR / "output"
DB_PATH = OUTPUT_DIR / "dwh.sqlite"
REPORT_PATH = OUTPUT_DIR / "report.md"


def main() -> None:
    raw_data = extract_all(DATA_DIR)
    transformed_data = transform(raw_data)
    load_all(DB_PATH, SCHEMA_PATH, transformed_data)
    summary = build_report(DB_PATH, REPORT_PATH)

    print("ETL завершен")
    print(f"SQLite ХД: {DB_PATH}")
    print(f"Отчет: {REPORT_PATH}")
    print(f"Общая сумма продаж: {summary['total_sales']}")
    print(f"Негативных отзывов: {summary['negative_reviews']}")


if __name__ == "__main__":
    main()
