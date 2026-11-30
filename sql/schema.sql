CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE TABLE dim_customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id  VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dim_product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_id  VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dim_country (
    country_key  INT AUTO_INCREMENT PRIMARY KEY,
    country_code CHAR(2) NOT NULL UNIQUE
);

CREATE TABLE dim_date (
    date_key          INT PRIMARY KEY,
    full_date         DATE NOT NULL UNIQUE,
    calendar_year     SMALLINT NOT NULL,
    calendar_quarter  TINYINT NOT NULL,
    calendar_month    TINYINT NOT NULL,
    month_name        VARCHAR(10) NOT NULL,
    day_of_month      TINYINT NOT NULL,
    day_of_week       TINYINT NOT NULL,
    day_name          VARCHAR(10) NOT NULL,
    is_weekend        BOOLEAN NOT NULL
);

CREATE TABLE fact_orders (
    order_id      BIGINT PRIMARY KEY,
    customer_key  INT NOT NULL,
    product_key   INT NOT NULL,
    country_key   INT NOT NULL,
    date_key      INT NOT NULL,
    quantity      INT NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    total_amount  DECIMAL(12,2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    source_file   VARCHAR(255),
    loaded_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_key) REFERENCES dim_customer (customer_key),
    FOREIGN KEY (product_key)  REFERENCES dim_product (product_key),
    FOREIGN KEY (country_key)  REFERENCES dim_country (country_key),
    FOREIGN KEY (date_key)     REFERENCES dim_date (date_key)
);