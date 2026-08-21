CREATE TABLE IF NOT EXISTS main.ecom_bronze.customers (
    customer_id INT,
    customer_name STRING,
    email STRING,
    country STRING
)
USING DELTA;

CREATE TABLE IF NOT EXISTS main.ecom_bronze.orders (
    order_id INT,
    customer_id INT,
    order_date DATE,
    amount DECIMAL(10, 2),
    status STRING
)
USING DELTA;
