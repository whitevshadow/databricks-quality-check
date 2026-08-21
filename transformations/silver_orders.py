# Databricks notebook source
# MAGIC %md
# MAGIC # Silver Orders
# MAGIC
# MAGIC Keeps valid orders and normalizes order status values.

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE main.ecom_silver.orders_clean AS
SELECT
    order_id,
    customer_id,
    order_date,
    amount,
    UPPER(TRIM(status)) AS status
FROM main.ecom_bronze.orders
WHERE order_id IS NOT NULL
  AND customer_id IS NOT NULL
  AND order_date IS NOT NULL
  AND amount IS NOT NULL
  AND amount >= 0
  AND status IS NOT NULL
""")

# COMMAND ----------

spark.sql("""
SELECT *
FROM main.ecom_silver.orders_clean
ORDER BY order_id
""").display()
