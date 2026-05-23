"""Расчет простых BI-показателей и формирование markdown-отчета."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def fetch_all(connection: sqlite3.Connection, query: str) -> list[sqlite3.Row]:
    connection.row_factory = sqlite3.Row
    return list(connection.execute(query))


def money(value: float | int | None) -> str:
    return f"{float(value or 0):,.2f}".replace(",", " ")


def build_report(db_path: Path, report_path: Path) -> dict[str, object]:
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        total_sales = connection.execute(
            "SELECT COALESCE(SUM(net_amount), 0) FROM fact_sales WHERE is_return = 0"
        ).fetchone()[0]

        sales_by_channel = fetch_all(
            connection,
            """
            SELECT c.channel_name, SUM(s.net_amount) AS amount
            FROM fact_sales s
            JOIN dim_channel c ON c.channel_id = s.channel_id
            WHERE s.is_return = 0
            GROUP BY c.channel_name
            ORDER BY amount DESC
            """,
        )

        top_products = fetch_all(
            connection,
            """
            SELECT p.product_name, SUM(s.quantity) AS quantity, SUM(s.net_amount) AS amount
            FROM fact_sales s
            JOIN dim_product p ON p.product_id = s.product_id
            WHERE s.is_return = 0
            GROUP BY p.product_name
            ORDER BY amount DESC
            LIMIT 5
            """,
        )

        low_stock = fetch_all(
            connection,
            """
            SELECT p.product_name, st.store_name, f.quantity_available
            FROM fact_stock f
            JOIN dim_product p ON p.product_id = f.product_id
            JOIN dim_store st ON st.store_id = f.store_id
            WHERE f.quantity_available <= 5
            ORDER BY f.quantity_available ASC
            """,
        )

        negative_reviews = connection.execute(
            """
            SELECT COUNT(*)
            FROM fact_reviews
            WHERE sentiment = 'negative' OR is_complaint = 1 OR rating <= 2
            """
        ).fetchone()[0]

    lines = [
        "# Отчет по учебному ETL",
        "",
        f"- Общая сумма продаж: **{money(total_sales)}**",
        f"- Количество негативных отзывов: **{negative_reviews}**",
        "",
        "## Продажи по каналам",
        "",
        "| Канал | Сумма продаж |",
        "|---|---:|",
    ]

    for row in sales_by_channel:
        lines.append(f"| {row['channel_name']} | {money(row['amount'])} |")

    lines.extend([
        "",
        "## Топ товаров",
        "",
        "| Товар | Количество | Сумма продаж |",
        "|---|---:|---:|",
    ])

    for row in top_products:
        lines.append(f"| {row['product_name']} | {row['quantity']} | {money(row['amount'])} |")

    lines.extend([
        "",
        "## Товары с низким остатком",
        "",
        "| Товар | Магазин / склад | Доступный остаток |",
        "|---|---|---:|",
    ])

    for row in low_stock:
        lines.append(f"| {row['product_name']} | {row['store_name']} | {row['quantity_available']} |")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "total_sales": total_sales,
        "sales_by_channel": len(sales_by_channel),
        "top_products": len(top_products),
        "low_stock": len(low_stock),
        "negative_reviews": negative_reviews,
    }
