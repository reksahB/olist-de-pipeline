-- 05_load_bronze.sql
-- Loads the 9 CSV files and the exchange-rate JSON from S3 into Bronze,
-- and logs every load. Run files 02, 03 and 04 first.
-- Safe to run again: COPY skips files it has already loaded.
--
-- Each source has two steps that must run together, in this order:
--   1. COPY reads the files. Columns are matched by name.
--   2. INSERT saves the result of that COPY in the log.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE OLIST_WH;
USE SCHEMA OLIST_DB.BRONZE;

-- 1. orders
COPY INTO ORDERS
FROM @S3_RAW_STAGE/raw/olist/orders/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'orders', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 2. order_items
COPY INTO ORDER_ITEMS
FROM @S3_RAW_STAGE/raw/olist/order_items/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'order_items', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 3. payments
COPY INTO PAYMENTS
FROM @S3_RAW_STAGE/raw/olist/payments/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'payments', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 4. reviews (the CSV copy)
COPY INTO REVIEWS
FROM @S3_RAW_STAGE/raw/olist/reviews/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'reviews', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 5. customers
COPY INTO CUSTOMERS
FROM @S3_RAW_STAGE/raw/olist/customers/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'customers', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 6. sellers
COPY INTO SELLERS
FROM @S3_RAW_STAGE/raw/olist/sellers/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'sellers', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 7. products
COPY INTO PRODUCTS
FROM @S3_RAW_STAGE/raw/olist/products/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'products', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 8. geolocation
COPY INTO GEOLOCATION
FROM @S3_RAW_STAGE/raw/olist/geolocation/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'geolocation', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 9. category_translation
COPY INTO CATEGORY_TRANSLATION
FROM @S3_RAW_STAGE/raw/olist/category_translation/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_HDR')
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE
INCLUDE_METADATA = (_file = METADATA$FILENAME, _loaded_at = METADATA$START_SCAN_TIME)
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'category_translation', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- 10. Exchange rates. JSON has no header row, so we pick the values ourselves:
-- $1 is the whole JSON record.
COPY INTO FX_RAW (raw, _file, _loaded_at)
FROM (SELECT $1, METADATA$FILENAME, METADATA$START_SCAN_TIME
      FROM @S3_RAW_STAGE/raw/fx/)
FILE_FORMAT = (FORMAT_NAME = 'FF_JSON_ARRAY')
ON_ERROR = 'ABORT_STATEMENT';

INSERT INTO OLIST_DB.AUDIT.LOAD_LOG (run_id, source, file_name, rows_loaded, errors, status)
SELECT 'manual-day4', 'fx', r:file::STRING,
       COALESCE(r:rows_loaded::NUMBER, 0), COALESCE(r:errors_seen::NUMBER, 0), r:status::STRING
FROM (SELECT OBJECT_CONSTRUCT(*) AS r FROM TABLE(RESULT_SCAN(LAST_QUERY_ID())));

-- Check: one line per source, 10 lines in total.
SELECT source,
       COUNT(file_name) AS files,
       SUM(rows_loaded) AS total_rows,
       SUM(errors)      AS total_errors
FROM OLIST_DB.AUDIT.LOAD_LOG
WHERE run_id = 'manual-day4'
GROUP BY source
ORDER BY source;