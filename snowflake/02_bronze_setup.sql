-- 02_bronze_setup.sql
-- Creates the warehouse, schemas and file formats needed for the Bronze loads.
-- Safe to run again: it does not touch any table data.

USE ROLE ACCOUNTADMIN;

-- Smallest warehouse. It stops after 60 idle seconds to save credits.
CREATE WAREHOUSE IF NOT EXISTS OLIST_WH
  WAREHOUSE_SIZE = XSMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;

USE WAREHOUSE OLIST_WH;

-- BRONZE already exists from Day 1. These are the other three.
CREATE SCHEMA IF NOT EXISTS OLIST_DB.SILVER;  -- clean tables
CREATE SCHEMA IF NOT EXISTS OLIST_DB.GOLD;    -- star schema for reports
CREATE SCHEMA IF NOT EXISTS OLIST_DB.AUDIT;   -- load logs

USE SCHEMA OLIST_DB.BRONZE;

-- CSV files: read column names from the first row.
-- Empty values become NULL. Backslashes in the data stay as plain text.
-- The column-count check is off because our tables have two extra
-- audit columns (_file, _loaded_at) that are not in the CSV files.
CREATE OR REPLACE FILE FORMAT FF_CSV_HDR
  TYPE = CSV
  PARSE_HEADER = TRUE
  FIELD_OPTIONALLY_ENCLOSED_BY = '"'
  ESCAPE_UNENCLOSED_FIELD = NONE
  ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE
  NULL_IF = ('');

-- Review files: one JSON record per line.
CREATE OR REPLACE FILE FORMAT FF_JSON
  TYPE = JSON;

-- Exchange-rate files: one big list, split into one row per rate.
CREATE OR REPLACE FILE FORMAT FF_JSON_ARRAY
  TYPE = JSON
  STRIP_OUTER_ARRAY = TRUE;

-- Check: this should list the three formats above.
SHOW FILE FORMATS IN SCHEMA OLIST_DB.BRONZE;