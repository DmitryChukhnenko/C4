"""Нормализация данных и подготовка простой схемы звезда."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any


MONTH_NAMES = {
    1: "Январь",
    2: "Февраль",
    3: "Март",
    4: "Апрель",
    5: "Май",
    6: "Июнь",
    7: "Июль",
    8: "Август",
    9: "Сентябрь",
    10: "Октябрь",
    11: "Ноябрь",
    12: "Декабрь",
}

CHANNELS = {
    "online": {
        "channel_id": 1,
        "channel_code": "online",
        "channel_name": "Интернет-магазин B2C",
        "channel_type": "online",
        "is_online": True,
    },
    "mobile": {
        "channel_id": 2,
        "channel_code": "mobile",
        "channel_name": "Мобильное приложение B2C",
        "channel_type": "online",
        "is_online": True,
    },
    "offline": {
        "channel_id": 3,
        "channel_code": "offline",
        "channel_name": "Офлайн-продажи",
        "channel_type": "offline",
        "is_online": False,
    },
    "social": {
        "channel_id": 4,
        "channel_code": "social",
        "channel_name": "Социальные сети",
        "channel_type": "social",
        "is_online": True,
    },
    "service": {
        "channel_id": 5,
        "channel_code": "service",
        "channel_name": "CRM / 1С SD",
        "channel_type": "service",
        "is_online": False,
    },
}


def parse_datetime(value: str) -> datetime:
    formats = (
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y/%m/%d %H:%M",
        "%d.%m.%Y %H:%M",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%d.%m.%Y",
    )

    for date_format in formats:
        try:
            return datetime.strptime(value, date_format)
        except ValueError:
            pass

    raise ValueError(f"Неизвестный формат даты: {value}")


def date_id(value: datetime) -> int:
    return int(value.strftime("%Y%m%d"))


def normalize_channel(value: str) -> str:
    cleaned = value.strip().lower()

    if cleaned in {"web", "site", "internet", "online"}:
        return "online"
    if cleaned in {"app", "mobile", "mobile_app"}:
        return "mobile"
    if cleaned in {"store", "pos", "offline"}:
        return "offline"
    if cleaned in {"social", "social_media"}:
        return "social"
    if cleaned in {"service", "crm", "sd"}:
        return "service"

    raise ValueError(f"Неизвестный канал продаж: {value}")


def normalize_product_name(value: str) -> str:
    collapsed = " ".join(value.strip().split())
    known_names = {
        "смартфон x100": "Смартфон X100",
        "ноутбук pro 14": "Ноутбук Pro 14",
        "умные часы fit": "Умные часы Fit",
        "наушники air sound": "Наушники Air Sound",
    }
    return known_names.get(collapsed.lower(), collapsed[:1].upper() + collapsed[1:])


def clean_text(value: str) -> str:
    return " ".join(value.strip().split())


def as_decimal(value: Any) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))


def decimal_to_text(value: Decimal) -> str:
    return format(value, "f")


def product_price(row: dict[str, Any]) -> Decimal:
    if "current_price" in row:
        return as_decimal(row["current_price"])

    gross_amount = as_decimal(row.get("gross_amount", "0"))
    quantity = Decimal(str(row.get("quantity", 1)))
    if quantity == 0:
        return Decimal("0.00")

    return (gross_amount / quantity).quantize(Decimal("0.01"))


def build_date_row(value: datetime) -> dict[str, Any]:
    return {
        "date_id": date_id(value),
        "full_date": value.date().isoformat(),
        "day_number": value.day,
        "month_number": value.month,
        "month_name": MONTH_NAMES[value.month],
        "quarter_number": (value.month - 1) // 3 + 1,
        "year_number": value.year,
        "is_weekend": value.weekday() >= 5,
    }


def transform(raw: dict[str, list[dict[str, Any]]]) -> dict[str, list[dict[str, Any]]]:
    dates: dict[int, dict[str, Any]] = {}
    products: dict[str, dict[str, Any]] = {}
    customers: dict[str, dict[str, Any]] = {}
    stores: dict[str, dict[str, Any]] = {
        "WEB": {
            "store_code": "WEB",
            "store_name": "Интернет-магазин B2C",
            "city": "Онлайн",
            "address": "Онлайн-канал",
            "store_type": "онлайн",
            "opening_date": "2024-01-01",
            "is_active": True,
        },
        "MOBILE": {
            "store_code": "MOBILE",
            "store_name": "Мобильное приложение B2C",
            "city": "Онлайн",
            "address": "Мобильный канал",
            "store_type": "онлайн",
            "opening_date": "2024-01-01",
            "is_active": True,
        },
    }

    for customer in raw["crm_customers"]:
        registration_date = parse_datetime(customer["registration_date"]).date().isoformat()
        customers[customer["external_customer_number"]] = {
            "external_customer_number": customer["external_customer_number"],
            "customer_name": customer["customer_name"].strip(),
            "city": customer["city"].strip(),
            "registration_date": registration_date,
            "loyalty_level": customer["loyalty_level"].strip(),
            "segment": customer["segment"].strip(),
            "is_active": bool(customer["is_active"]),
        }

    sales_sources = raw["online_orders"] + raw["mobile_orders"] + raw["trade1c_sales"]
    stock_sources = raw["wms_stock"]
    review_sources = raw["social_reviews"]

    for row in sales_sources + stock_sources + review_sources:
        product_code = row["product_code"]
        if product_code not in products:
            products[product_code] = {
                "product_code": product_code,
                "product_name": normalize_product_name(row["product_name"]),
                "category_name": row.get("category_name", "Не указано").strip(),
                "brand_name": row.get("brand_name", "Не указано").strip(),
                "supplier_name": row.get("supplier_name", "Не указано").strip(),
                "current_price": decimal_to_text(product_price(row)),
                "is_active": True,
            }

    for row in raw["trade1c_sales"] + raw["wms_stock"]:
        store_code = row["store_code"]
        if store_code not in stores:
            stores[store_code] = {
                "store_code": store_code,
                "store_name": row.get("store_name", store_code).strip(),
                "city": row.get("city", "Не указано").strip(),
                "address": row.get("address", "Не указано").strip(),
                "store_type": row.get("store_type", "магазин").strip(),
                "opening_date": "2024-01-01",
                "is_active": True,
            }

    product_ids = {code: index for index, code in enumerate(sorted(products), start=1)}
    customer_ids = {code: index for index, code in enumerate(sorted(customers), start=1)}
    store_ids = {code: index for index, code in enumerate(sorted(stores), start=1)}
    channel_ids = {code: row["channel_id"] for code, row in CHANNELS.items()}

    fact_sales: list[dict[str, Any]] = []
    for index, row in enumerate(sales_sources, start=1):
        sale_dt = parse_datetime(row["order_datetime"])
        dates[date_id(sale_dt)] = build_date_row(sale_dt)

        channel_code = normalize_channel(row["channel"])
        gross_amount = as_decimal(row["gross_amount"])
        discount_amount = as_decimal(row["discount_amount"])
        net_amount = gross_amount - discount_amount

        fact_sales.append({
            "sale_id": index,
            "order_number": row["order_number"],
            "date_id": date_id(sale_dt),
            "product_id": product_ids[row["product_code"]],
            "customer_id": customer_ids[row["customer_external_id"]],
            "channel_id": channel_ids[channel_code],
            "store_id": store_ids[row["store_code"]],
            "sale_datetime": sale_dt.isoformat(sep=" "),
            "quantity": int(row["quantity"]),
            "gross_amount": decimal_to_text(gross_amount),
            "discount_amount": decimal_to_text(discount_amount),
            "net_amount": decimal_to_text(net_amount),
            "is_return": bool(row["is_return"]),
        })

    fact_stock: list[dict[str, Any]] = []
    for index, row in enumerate(stock_sources, start=1):
        stock_dt = parse_datetime(row["stock_datetime"])
        dates[date_id(stock_dt)] = build_date_row(stock_dt)

        fact_stock.append({
            "stock_id": index,
            "date_id": date_id(stock_dt),
            "product_id": product_ids[row["product_code"]],
            "store_id": store_ids[row["store_code"]],
            "stock_datetime": stock_dt.isoformat(sep=" "),
            "quantity_available": int(row["quantity_available"]),
            "quantity_reserved": int(row["quantity_reserved"]),
            "stock_value": decimal_to_text(as_decimal(row["stock_value"])),
        })

    fact_reviews: list[dict[str, Any]] = []
    for index, row in enumerate(review_sources, start=1):
        review_dt = parse_datetime(row["review_datetime"])
        dates[date_id(review_dt)] = build_date_row(review_dt)
        rating = int(row["rating"])
        sentiment = row["sentiment"].strip().lower()

        fact_reviews.append({
            "review_id": index,
            "date_id": date_id(review_dt),
            "product_id": product_ids[row["product_code"]],
            "customer_id": customer_ids[row["customer_external_id"]],
            "channel_id": channel_ids["social"],
            "review_datetime": review_dt.isoformat(sep=" "),
            "source_name": row["source_name"].strip(),
            "review_text": clean_text(row["review_text"]),
            "rating": rating,
            "sentiment": sentiment,
            "is_complaint": sentiment == "negative" or rating <= 2,
        })

    fact_service_tickets: list[dict[str, Any]] = []
    for index, row in enumerate(raw["service_tickets"], start=1):
        created_dt = parse_datetime(row["created_datetime"])
        closed_dt = parse_datetime(row["closed_datetime"])
        dates[date_id(created_dt)] = build_date_row(created_dt)
        resolution_hours = Decimal(str((closed_dt - created_dt).total_seconds() / 3600)).quantize(Decimal("0.01"))

        fact_service_tickets.append({
            "ticket_id": index,
            "external_ticket_number": row["external_ticket_number"],
            "date_id": date_id(created_dt),
            "customer_id": customer_ids[row["customer_external_id"]],
            "channel_id": channel_ids[normalize_channel(row["channel"])],
            "created_datetime": created_dt.isoformat(sep=" "),
            "closed_datetime": closed_dt.isoformat(sep=" "),
            "topic": row["topic"].strip(),
            "description": clean_text(row["description"]),
            "priority": row["priority"].strip(),
            "status": row["status"].strip(),
            "resolution_time_hours": decimal_to_text(resolution_hours),
            "is_sla_breached": bool(row["is_sla_breached"]),
        })

    dim_product = [
        {"product_id": product_ids[code], **products[code]}
        for code in sorted(products)
    ]
    dim_customer = [
        {"customer_id": customer_ids[code], **customers[code]}
        for code in sorted(customers)
    ]
    dim_channel = [CHANNELS[code] for code in ("online", "mobile", "offline", "social", "service")]
    dim_store = [
        {"store_id": store_ids[code], **stores[code]}
        for code in sorted(stores)
    ]

    return {
        "dim_date": [dates[key] for key in sorted(dates)],
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "dim_channel": dim_channel,
        "dim_store": dim_store,
        "fact_sales": fact_sales,
        "fact_stock": fact_stock,
        "fact_reviews": fact_reviews,
        "fact_service_tickets": fact_service_tickets,
    }
