
-- 03_bronze_tables.sql
-- Creates 11 empty Bronze tables. Run 02_bronze_setup.sql first.
-- Safe to run again: existing tables and their data are kept.
-- Every table ends with two audit columns:
--   _file      = which S3 file the row came from
--   _loaded_at = when the row was loaded

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE OLIST_WH;
USE SCHEMA OLIST_DB.BRONZE;

-- One row per order
CREATE TABLE IF NOT EXISTS ORDERS (
  order_id STRING,
  customer_id STRING,
  order_status STRING,
  order_purchase_timestamp STRING,
  order_approved_at STRING,
  order_delivered_carrier_date STRING,
  order_delivered_customer_date STRING,
  order_estimated_delivery_date STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- One row per item in an order
CREATE TABLE IF NOT EXISTS ORDER_ITEMS (
  order_id STRING,
  order_item_id STRING,
  product_id STRING,
  seller_id STRING,
  shipping_limit_date STRING,
  price STRING,
  freight_value STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- One row per payment. An order can have several.
CREATE TABLE IF NOT EXISTS PAYMENTS (
  order_id STRING,
  payment_sequential STRING,
  payment_type STRING,
  payment_installments STRING,
  payment_value STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Reviews from the CSV. Silver will use REVIEWS_RAW (JSON) instead.
CREATE TABLE IF NOT EXISTS REVIEWS (
  review_id STRING,
  order_id STRING,
  review_score STRING,
  review_comment_title STRING,
  review_comment_message STRING,
  review_creation_date STRING,
  review_answer_timestamp STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- customer_id is new for every order. customer_unique_id is the person.
CREATE TABLE IF NOT EXISTS CUSTOMERS (
  customer_id STRING,
  customer_unique_id STRING,
  customer_zip_code_prefix STRING,
  customer_city STRING,
  customer_state STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- One row per seller
CREATE TABLE IF NOT EXISTS SELLERS (
  seller_id STRING,
  seller_zip_code_prefix STRING,
  seller_city STRING,
  seller_state STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- "lenght" is misspelled in the Olist file. Keep it, because COPY matches
-- columns by name and would leave a corrected name empty.
CREATE TABLE IF NOT EXISTS PRODUCTS (
  product_id STRING,
  product_category_name STRING,
  product_name_lenght STRING,
  product_description_lenght STRING,
  product_photos_qty STRING,
  product_weight_g STRING,
  product_length_cm STRING,
  product_height_cm STRING,
  product_width_cm STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Map points. Many rows per zip prefix.
CREATE TABLE IF NOT EXISTS GEOLOCATION (
  geolocation_zip_code_prefix STRING,
  geolocation_lat STRING,
  geolocation_lng STRING,
  geolocation_city STRING,
  geolocation_state STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Portuguese category name to English
CREATE TABLE IF NOT EXISTS CATEGORY_TRANSLATION (
  product_category_name STRING,
  product_category_name_english STRING,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Exchange rates. VARIANT is a column type that holds JSON.
CREATE TABLE IF NOT EXISTS FX_RAW (
  raw VARIANT,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Reviews as JSON. Snowpipe will fill this table.
CREATE TABLE IF NOT EXISTS REVIEWS_RAW (
  raw VARIANT,
  _file STRING,
  _loaded_at TIMESTAMP_LTZ
);

-- Check: this should list 11 tables.
SHOW TABLES IN SCHEMA OLIST_DB.BRONZE;