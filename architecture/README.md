# AWS Serverless Data Pipeline Architecture

## Overview

This architecture diagram illustrates the end-to-end workflow of a serverless retail data pipeline built using AWS managed services. The pipeline automates data ingestion, validation, cleansing, transformation, metadata creation, monitoring, notifications, and scheduling without requiring server management.

---

## Architecture Diagram

![AWS Serverless Data Pipeline Architecture](AWS_Serverless_Data_Pipeline_Architecture.png)

---

## Architecture Components

### 1. Data Source

Retail sales datasets (CSV or Parquet) are uploaded by users into the Amazon S3 Landing Zone.

---

### 2. Amazon S3 – Landing Zone

The Landing Zone serves as the entry point for all incoming datasets.

- Stores newly uploaded files
- Triggers an S3 Event Notification upon upload

---

### 3. AWS Lambda

The Lambda function validates incoming files before they enter the ETL pipeline.

Validation includes:

- Supported file type (.csv or .parquet)
- Non-empty file check

If validation succeeds, the file is copied to the Raw Zone.

---

### 4. Amazon S3 – Raw Zone

The Raw Zone stores validated source files exactly as received.

This layer acts as the input for the AWS Glue Cleansing Job.

---

### 5. AWS Glue Cleansing Job

The first ETL job performs data cleansing by:

- Reading raw datasets
- Removing duplicate records
- Removing rows with missing mandatory values
- Converting CSV files into Parquet format
- Writing cleaned data to the Processed Zone

---

### 6. Amazon S3 – Processed Zone

The Processed Zone stores cleaned Parquet datasets that are ready for business transformations.

---

### 7. AWS Glue Transformation Job

The second ETL job performs business transformations by:

- Reading processed data
- Calculating Total Sales including GST
- Categorizing sales as High, Medium, or Low
- Creating Year and Month partition columns
- Writing optimized Parquet files to the Curated Zone

---

### 8. Amazon S3 – Curated Zone

The Curated Zone contains analytics-ready datasets optimized for reporting and querying.

---

### 9. AWS Glue Crawler

The Glue Crawler scans the Curated Zone and automatically discovers dataset schemas.

---

### 10. AWS Glue Data Catalog

The Glue Data Catalog stores metadata for curated datasets, making them available for analytics services such as Amazon Athena.

---

### 11. Amazon CloudWatch

CloudWatch provides centralized monitoring by collecting:

- Lambda execution logs
- Glue job logs
- Error logs
- Performance metrics

CloudWatch Alarms notify administrators whenever pipeline failures occur.

---

### 12. Amazon SNS

Amazon SNS sends email notifications for:

- Successful Glue Job execution
- Failed Glue Job execution
- Lambda execution failures

---

### 13. Amazon EventBridge

Amazon EventBridge automates pipeline execution by scheduling:

- Daily Glue Crawlers
- Glue Transformation Jobs

This enables fully automated data processing.

---

### 14. AWS IAM

IAM Roles provide secure permissions for AWS services.

Roles used include:

- Lambda Execution Role
- AWS Glue Service Role

---

## End-to-End Workflow

```
Retail Dataset Upload
        │
        ▼
Landing Zone (Amazon S3)
        │
        ▼
S3 Event Notification
        │
        ▼
AWS Lambda Validation
        │
        ▼
Raw Zone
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

CloudWatch continuously monitors the pipeline, Amazon SNS sends notifications, and EventBridge schedules automated executions.

---

## AWS Services Used

| AWS Service | Purpose |
|-------------|---------|
| Amazon S3 | Multi-layer data lake storage |
| AWS Lambda | File validation and ingestion |
| AWS Glue | ETL processing |
| AWS Glue Crawler | Schema discovery |
| AWS Glue Data Catalog | Metadata management |
| Amazon CloudWatch | Monitoring and logging |
| Amazon SNS | Email notifications |
| Amazon EventBridge | Workflow scheduling |
| AWS IAM | Access management |

---

## Key Features

- Fully Serverless Architecture
- Automated Data Ingestion
- Data Validation
- ETL Processing
- Data Cleansing
- Business Transformation
- Metadata Management
- Monitoring and Logging
- Email Notifications
- Scheduled Pipeline Execution

---

## Outcome

The architecture enables an automated, scalable, and cost-efficient retail data processing pipeline. By leveraging AWS managed services, the solution minimizes operational overhead while ensuring reliable data processing, monitoring, and cataloging.

---

## Author

**Shubham Kumar Jha**

AWS Serverless Data Pipeline Project