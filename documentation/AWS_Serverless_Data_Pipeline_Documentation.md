# AWS Serverless Data Pipeline Documentation

## Project Overview

This project implements an end-to-end serverless data pipeline using AWS managed services. The pipeline automatically processes retail sales data uploaded to Amazon S3, performs data cleansing and transformation using AWS Glue, stores optimized data in different storage layers, catalogs the processed data, and enables monitoring through AWS services.

---

# Objectives

- Automate retail sales data processing
- Perform ETL using AWS Glue
- Store optimized data in Parquet format
- Build a serverless data engineering workflow
- Enable monitoring and notifications

---

# Architecture

```
                Upload Dataset
                      │
                      ▼
                Landing (Amazon S3)
                      │
                      ▼
               AWS Lambda Validation
                      │
                      ▼
                 Raw Zone (S3)
                      │
                      ▼
           Glue Cleansing Job
                      │
                      ▼
              Processed Zone
                      │
                      ▼
        Glue Transformation Job
                      │
                      ▼
               Curated Zone
                      │
                      ▼
               Glue Crawler
                      │
                      ▼
          Glue Data Catalog
```

---

# Data Pipeline

## Landing Layer

Stores uploaded CSV or Parquet files.

---

## Raw Layer

Stores validated source files.

---

## Processed Layer

Contains cleaned data after:

- Removing duplicates
- Removing null records
- Converting CSV to Parquet

---

## Curated Layer

Contains transformed business-ready data with additional calculated columns.

---

# Glue Cleansing Job

Functions performed:

- Read raw data
- Remove duplicate records
- Remove null values
- Perform data quality validation
- Convert CSV to Parquet
- Store cleaned dataset

---

# Glue Transformation Job

Functions performed:

- Read processed data
- Calculate Total Sales with GST
- Categorize sales
- Generate Year and Month partitions
- Store partitioned Parquet files

---

# AWS Services Used

| Service | Purpose |
|----------|---------|
| Amazon S3 | Data Lake Storage |
| AWS Lambda | File Validation |
| AWS Glue | ETL Processing |
| Glue Crawler | Metadata Discovery |
| Glue Data Catalog | Metadata Repository |
| Amazon CloudWatch | Monitoring |
| Amazon SNS | Notifications |
| Amazon EventBridge | Scheduling |
| IAM | Permissions |

---

# Technologies

- AWS Glue
- Apache Spark
- PySpark
- Amazon S3
- Parquet
- Snappy Compression

---

# Features

- Serverless Architecture
- Automated ETL
- Data Cleansing
- Business Transformation
- Metadata Catalog
- Cloud Monitoring
- Email Notifications
- Scheduled Execution

---

# Future Improvements

- Athena Integration
- Data Quality Rules
- Incremental Processing
- Glue Job Bookmarks
- Data Aggregation Jobs

---

# Author

Shubham Kumar Jha