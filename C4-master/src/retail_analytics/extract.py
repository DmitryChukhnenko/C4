"""Чтение моковых JSON-источников."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


SOURCE_FILES = {
    "online_orders": "online_orders.json",
    "mobile_orders": "mobile_orders.json",
    "crm_customers": "crm_customers.json",
    "wms_stock": "wms_stock.json",
    "trade1c_sales": "trade1c_sales.json",
    "social_reviews": "social_reviews.json",
    "service_tickets": "service_tickets.json",
}


def read_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"Ожидался JSON-массив: {path}")

    return data


def extract_all(data_dir: Path) -> dict[str, list[dict[str, Any]]]:
    extracted: dict[str, list[dict[str, Any]]] = {}

    for source_name, file_name in SOURCE_FILES.items():
        extracted[source_name] = read_json(data_dir / file_name)

    return extracted
