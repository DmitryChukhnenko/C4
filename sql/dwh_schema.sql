PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS fact_service_tickets;
DROP TABLE IF EXISTS fact_reviews;
DROP TABLE IF EXISTS fact_stock;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_store;
DROP TABLE IF EXISTS dim_channel;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE NOT NULL,
    day_number INTEGER NOT NULL,
    month_number INTEGER NOT NULL,
    month_name VARCHAR NOT NULL,
    quarter_number INTEGER NOT NULL,
    year_number INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE dim_product (
    product_id INTEGER PRIMARY KEY,
    product_code VARCHAR NOT NULL UNIQUE,
    product_name VARCHAR NOT NULL,
    category_name VARCHAR NOT NULL,
    brand_name VARCHAR NOT NULL,
    supplier_name VARCHAR NOT NULL,
    current_price DECIMAL NOT NULL,
    is_active BOOLEAN NOT NULL
);

CREATE TABLE dim_customer (
    customer_id INTEGER PRIMARY KEY,
    external_customer_number VARCHAR NOT NULL UNIQUE,
    customer_name VARCHAR NOT NULL,
    city VARCHAR NOT NULL,
    registration_date DATE NOT NULL,
    loyalty_level VARCHAR NOT NULL,
    segment VARCHAR NOT NULL,
    is_active BOOLEAN NOT NULL
);

CREATE TABLE dim_channel (
    channel_id INTEGER PRIMARY KEY,
    channel_code VARCHAR NOT NULL UNIQUE,
    channel_name VARCHAR NOT NULL,
    channel_type VARCHAR NOT NULL,
    is_online BOOLEAN NOT NULL
);

CREATE TABLE dim_store (
    store_id INTEGER PRIMARY KEY,
    store_code VARCHAR NOT NULL UNIQUE,
    store_name VARCHAR NOT NULL,
    city VARCHAR NOT NULL,
    address VARCHAR NOT NULL,
    store_type VARCHAR NOT NULL,
    opening_date DATE NOT NULL,
    is_active BOOLEAN NOT NULL
);

CREATE TABLE fact_sales (
    sale_id INTEGER PRIMARY KEY,
    order_number VARCHAR NOT NULL,
    date_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    store_id INTEGER NOT NULL,
    sale_datetime DATETIME NOT NULL,
    quantity INTEGER NOT NULL,
    gross_amount DECIMAL NOT NULL,
    discount_amount DECIMAL NOT NULL,
    net_amount DECIMAL NOT NULL,
    is_return BOOLEAN NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id)
);

CREATE TABLE fact_stock (
    stock_id INTEGER PRIMARY KEY,
    date_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    store_id INTEGER NOT NULL,
    stock_datetime DATETIME NOT NULL,
    quantity_available INTEGER NOT NULL,
    quantity_reserved INTEGER NOT NULL,
    stock_value DECIMAL NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id)
);

CREATE TABLE fact_reviews (
    review_id INTEGER PRIMARY KEY,
    date_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    review_datetime DATETIME NOT NULL,
    source_name VARCHAR NOT NULL,
    review_text TEXT NOT NULL,
    rating INTEGER NOT NULL,
    sentiment VARCHAR NOT NULL,
    is_complaint BOOLEAN NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id)
);

CREATE TABLE fact_service_tickets (
    ticket_id INTEGER PRIMARY KEY,
    external_ticket_number VARCHAR NOT NULL,
    date_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    channel_id INTEGER NOT NULL,
    created_datetime DATETIME NOT NULL,
    closed_datetime DATETIME NOT NULL,
    topic VARCHAR NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    resolution_time_hours DECIMAL NOT NULL,
    is_sla_breached BOOLEAN NOT NULL,
    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id),
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id)
);
