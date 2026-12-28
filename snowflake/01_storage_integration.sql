USE ROLE ACCOUNTADMIN;

CREATE STORAGE INTEGRATION olist_s3_int
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::HHVJABM-MQ41361:ACCOUNTADMIN/olist-snowflake-role'
  STORAGE_ALLOWED_LOCATIONS = ('s3://olist-raw-bhasker-2026/');

USE ROLE ACCOUNTADMIN;
CREATE DATABASE IF NOT EXISTS olist_db;
CREATE SCHEMA IF NOT EXISTS olist_db.bronze;

CREATE STAGE olist_db.bronze.s3_raw_stage
  URL = 's3://olist-raw-bhasker-2026/'
  STORAGE_INTEGRATION = olist_s3_int;

LIST @olist_db.bronze.s3_raw_stage;