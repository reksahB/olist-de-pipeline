# Olist e-commerce data pipeline

An end-to-end data engineering project on about 100,000 real orders from Olist, a Brazilian online marketplace. It turns nine raw CSV files, exchange rates and customer reviews into clean tables that answer business questions.

> **Status: in progress.** The diagrams show the full design. The table below shows what is built so far.

## Questions it will answer

- How much was sold each month, in Brazilian reais, US dollars and Indian rupees?
- Which product categories earn the most?
- How do sales differ from one customer state to another?

## Architecture

![Data flows from the sources through Python and AWS S3 into Snowflake, then through Bronze, Silver and Gold](docs/architecture.png)

| Layer | What happens |
|---|---|
| Bronze | Exact copy of the source files |
| Silver | Correct data types, duplicates removed, bad rows set aside |
| Gold | Star schema, ready for reports |

## Data model

![Star schema with fact_order_items in the centre and customer, product, seller and date dimensions around it](docs/data_model.png)

## Progress

| Part | Tools | Status |
|---|---|---|
| S3 bucket and secure Snowflake access | AWS S3, IAM, Snowflake | Done |
| File checks and upload, with tests | Python, pytest | Done |
| Exchange-rate API loader, reviews as JSON | Python | Planned |
| Bronze tables and load audit | Snowflake | Planned |
| Silver tables | Matillion | Planned |
| Gold star schema and tests | dbt | Planned |
| Scheduling and alerts | Airflow | Planned |
| Tuning, access control and CI/CD | Snowflake, GitHub Actions | Planned |

## Data source

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle. The data files are not stored in this repo.
