-- 06_snowpipe.sql
-- Creates a pipe that loads new review files from S3 automatically.
-- Run 02_bronze_setup.sql and 03_bronze_tables.sql first.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE OLIST_WH;
USE SCHEMA OLIST_DB.BRONZE;

-- AUTO_INGEST = TRUE means: load when S3 says a new file has arrived.
-- We use IF NOT EXISTS, not OR REPLACE, because a replaced pipe forgets
-- which files it loaded and could load them twice.
CREATE PIPE IF NOT EXISTS REVIEWS_PIPE
  AUTO_INGEST = TRUE
AS
COPY INTO OLIST_DB.BRONZE.REVIEWS_RAW (raw, _file, _loaded_at)
FROM (SELECT $1, METADATA$FILENAME, METADATA$START_SCAN_TIME
      FROM @OLIST_DB.BRONZE.S3_RAW_STAGE/raw/reviews/)
FILE_FORMAT = (FORMAT_NAME = 'OLIST_DB.BRONZE.FF_JSON');

-- Files that were in S3 before the pipe existed sent no message,
-- so REFRESH asks the pipe to load them. It covers the last 7 days.
ALTER PIPE REVIEWS_PIPE REFRESH;

-- The notification_channel column is the address S3 will send messages to.
SHOW PIPES IN SCHEMA OLIST_DB.BRONZE;