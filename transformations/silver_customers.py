# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# MAGIC %md
# MAGIC # Silver Customers
# MAGIC
# MAGIC Cleans customer names, emails, and country values from the Bronze layer.

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE main.ecom_silver.customers_clean AS
SELECT
    customer_id,
    TRIM(customer_name) AS customer_name,
    LOWER(TRIM(email)) AS email,
    CASE
        WHEN UPPER(TRIM(country)) = 'USA' THEN 'USA'
        WHEN UPPER(TRIM(country)) = 'UK' THEN 'UK'
        WHEN UPPER(TRIM(country)) = 'INDIA' THEN 'India'
        ELSE TRIM(country)
    END AS country
FROM main.ecom_bronze.customers
""")

# COMMAND ----------

spark.sql("""
SELECT *
FROM main.ecom_silver.customers_clean
ORDER BY customer_id
""").display()
