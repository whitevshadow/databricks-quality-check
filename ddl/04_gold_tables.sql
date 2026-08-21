CREATE TABLE IF NOT EXISTS main.ecom_gold.customer_sales (
    customer_id INT,
    customer_name STRING,
    country STRING,
    total_orders BIGINT,
    total_revenue DECIMAL(20, 2)
)
USING DELTA;
