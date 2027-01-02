-- 04_audit.sql
-- Creates the load log and the list of sources to load.
-- Run 02_bronze_setup.sql and 03_bronze_tables.sql first.
-- Safe to run again: log rows are kept, and the source list is rewritten.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE OLIST_WH;
USE SCHEMA OLIST_DB.AUDIT;

-- One row per file loaded
CREATE TABLE IF NOT EXISTS LOAD_LOG (
  run_id STRING,
  source STRING,
  file_name STRING,
  rows_loaded NUMBER,
  errors NUMBER,
  status STRING,
  message STRING,
  logged_at TIMESTAMP_LTZ DEFAULT CURRENT_TIMESTAMP()
);

-- One row per CSV source. Set active to FALSE to skip a source.
CREATE TABLE IF NOT EXISTS SOURCE_CONTROL (
  source STRING,
  target_table STRING,
  stage_path STRING,
  active BOOLEAN
);

-- OVERWRITE empties the list before filling it, so a rerun adds no duplicates.
-- Paths start with raw/ because our stage points at the top of the bucket.
INSERT OVERWRITE INTO SOURCE_CONTROL (source, target_table, stage_path, active)
VALUES
  ('orders',               'OLIST_DB.BRONZE.ORDERS',               'raw/olist/orders/',               TRUE),
  ('order_items',          'OLIST_DB.BRONZE.ORDER_ITEMS',          'raw/olist/order_items/',          TRUE),
  ('payments',             'OLIST_DB.BRONZE.PAYMENTS',             'raw/olist/payments/',             TRUE),
  ('reviews',              'OLIST_DB.BRONZE.REVIEWS',              'raw/olist/reviews/',              TRUE),
  ('customers',            'OLIST_DB.BRONZE.CUSTOMERS',            'raw/olist/customers/',            TRUE),
  ('sellers',              'OLIST_DB.BRONZE.SELLERS',              'raw/olist/sellers/',              TRUE),
  ('products',             'OLIST_DB.BRONZE.PRODUCTS',             'raw/olist/products/',             TRUE),
  ('geolocation',          'OLIST_DB.BRONZE.GEOLOCATION',          'raw/olist/geolocation/',          TRUE),
  ('category_translation', 'OLIST_DB.BRONZE.CATEGORY_TRANSLATION', 'raw/olist/category_translation/', TRUE);

-- Check: this should show 9 rows.
SELECT * FROM SOURCE_CONTROL ORDER BY source;