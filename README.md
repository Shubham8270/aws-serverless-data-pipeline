# AWS Serverless Data Pipeline

## Overview

This project demonstrates the implementation of an end-to-end serverless data pipeline on AWS using fully managed cloud services. The pipeline automatically ingests, validates, processes, transforms, catalogs, monitors, and schedules retail sales data for analytics.

The solution is implemented entirely using the AWS Management Console without Infrastructure as Code (IaC).

---

## Project Workflow

```
CSV Upload
     │
     ▼
Amazon S3 (Landing)
     │
     ▼
AWS Lambda
(File Validation & Copy)
     │
     ▼
Amazon S3 (Raw)
     │
     ▼
AWS Glue ETL Job
(Data Cleansing)
     │
     ▼
Amazon S3 (Processed)
     │
     ▼
AWS Glue Transformation Job
     │
     ▼
Amazon S3 (Curated)
     │
     ▼
AWS Glue Crawler
     │
     ▼
Glue Data Catalog
     │
     ├────────► CloudWatch
     ├────────► SNS
     └────────► EventBridge
```

---

## AWS Services Used

- Amazon S3
- AWS Lambda
- AWS Glue ETL
- AWS Glue Crawler
- AWS Glue Data Catalog
- Amazon CloudWatch
- Amazon SNS
- Amazon EventBridge
- AWS IAM

---

## Features

- Automatic file ingestion
- File validation using AWS Lambda
- Data cleansing using AWS Glue
- Data transformation
- CSV to Parquet conversion
- Metadata cataloging
- CloudWatch monitoring
- SNS email notifications
- Automated scheduling using EventBridge

---

## Repository Structure

```
aws-serverless-data-pipeline
│
├── architecture/
├── dataset/
├── diagrams/
├── documentation/
├── glue/
├── lambda/
├── reports/
├── screenshots/
│
├── README.md
└── .gitignore
```

---

## Project Status

🚧 Currently Under Development

This repository is being developed step by step following the complete AWS implementation guide.

---

## Author

**Shubham Kumar Jha**