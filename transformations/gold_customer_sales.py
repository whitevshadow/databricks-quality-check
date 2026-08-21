# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# MAGIC %md
# MAGIC # Gold Customer Sales
# MAGIC
# MAGIC Aggregates completed order counts and revenue by customer.
# MAGIC Customers without completed orders are retained with zero totals.

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE main.ecom_gold.customer_sales AS
SELECT
    customer.customer_id,
    customer.customer_name,
    customer.country,
    COALESCE(sales.total_orders, 0) AS total_orders,
    COALESCE(sales.total_revenue, CAST(0.00 AS DECIMAL(20, 2))) AS total_revenue
FROM main.ecom_silver.customers_clean AS customer
LEFT JOIN (
    SELECT
        customer_id,
        COUNT(*) AS total_orders,
        CAST(SUM(amount) AS DECIMAL(20, 2)) AS total_revenue
    FROM main.ecom_silver.orders_clean
    WHERE status = 'COMPLETED'
    GROUP BY customer_id
) AS sales
    ON customer.customer_id = sales.customer_id
""")

# COMMAND ----------

spark.sql("""
SELECT *
FROM main.ecom_gold.customer_sales
ORDER BY customer_id
""").display()
