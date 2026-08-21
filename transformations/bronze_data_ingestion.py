# Databricks notebook source
# DBTITLE 1,Bronze Data Ingestion
# MAGIC %md
# MAGIC # Bronze Data Ingestion
# MAGIC
# MAGIC Loads raw CSV files from the `data` folder into Bronze layer tables:
# MAGIC - `customers.csv` → `main.ecom_bronze.customers`
# MAGIC - `orders.csv` → `main.ecom_bronze.orders`

# COMMAND ----------

# DBTITLE 1,Load customers CSV to bronze
# Load customers.csv into bronze layer
spark.sql("""
CREATE OR REPLACE TABLE main.ecom_bronze.customers
USING DELTA
AS
SELECT
    CAST(customer_id AS INT) AS customer_id,
    customer_name,
    email,
    country
FROM read_files(
    '/Workspace/Users/anish.bochare@neuleap.ai/ecom/data/customers.csv',
    format => 'csv',
    header => true
)
""")

print("✓ Customers data loaded to main.ecom_bronze.customers")

# COMMAND ----------

# DBTITLE 1,Load orders CSV to bronze
# Load orders.csv into bronze layer
spark.sql("""
CREATE OR REPLACE TABLE main.ecom_bronze.orders
USING DELTA
AS
SELECT
    CAST(order_id AS INT) AS order_id,
    CAST(customer_id AS INT) AS customer_id,
    CAST(order_date AS DATE) AS order_date,
    CAST(amount AS DECIMAL(10, 2)) AS amount,
    status
FROM read_files(
    '/Workspace/Users/anish.bochare@neuleap.ai/ecom/data/orders.csv',
    format => 'csv',
    header => true
)
""")

print("✓ Orders data loaded to main.ecom_bronze.orders")

# COMMAND ----------

# DBTITLE 1,Verify data loaded
# Verify the data was loaded
customers_count = spark.sql(
    "SELECT COUNT(*) as count FROM main.ecom_bronze.customers"
).collect()[0]['count']
orders_count = spark.sql(
    "SELECT COUNT(*) as count FROM main.ecom_bronze.orders"
).collect()[0]['count']

print("\n📊 Data Ingestion Summary:")
print(f"   Customers: {customers_count} rows")
print(f"   Orders: {orders_count} rows")

# COMMAND ----------

