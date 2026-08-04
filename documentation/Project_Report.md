# Project Report

## Title

**End-to-End Serverless Retail Data Pipeline using AWS**

---

# Abstract

The objective of this project is to build an automated data pipeline using AWS managed services. Retail sales data uploaded to Amazon S3 is automatically validated, processed, transformed, and stored in multiple storage layers. The pipeline eliminates manual intervention and prepares analytics-ready data using AWS Glue.

---

# Problem Statement

Retail organizations receive sales data daily from multiple branches. Processing this data manually is time-consuming and error-prone. This project automates the complete ETL workflow using AWS serverless services.

---

# Project Workflow

```
Upload File

        │

        ▼

Landing Zone

        │

        ▼

Lambda Validation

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

Glue Data Catalog
```

---

# Implementation

## Step 1

Created an Amazon S3 bucket with four storage layers.

- Landing
- Raw
- Processed
- Curated

---

## Step 2

Configured an AWS Lambda function to:

- Validate uploaded files
- Reject unsupported formats
- Reject empty files
- Copy valid files to Raw Zone

---

## Step 3

Created the **Retail Cleansing Job**.

Responsibilities:

- Remove duplicate rows
- Remove null values
- Convert data into Parquet
- Store cleaned dataset

---

## Step 4

Created the **Retail Transformation Job**.

Responsibilities:

- Calculate Total Sales including GST
- Categorize sales
- Generate partition columns
- Store transformed dataset

---

## Step 5

Configured Glue Crawler to populate the Glue Data Catalog.

---

## Step 6

Configured CloudWatch monitoring.

---

## Step 7

Configured SNS notifications.

---

## Step 8

Configured EventBridge scheduling.

---

# Results

The completed pipeline can automatically:

- Detect uploaded datasets
- Validate files
- Clean retail sales data
- Perform business transformations
- Convert CSV to Parquet
- Create metadata
- Monitor execution
- Send notifications

---

# Challenges Faced

- AWS Glue startup delay
- IAM permission configuration
- S3 event trigger configuration
- Dataset schema validation
- CloudWatch log monitoring

---

# Learning Outcomes

Through this project, I learned:

- AWS Data Engineering workflow
- ETL using AWS Glue
- Apache Spark with PySpark
- Amazon S3 Data Lake architecture
- Metadata management using Glue Catalog
- Serverless architecture
- AWS monitoring and notifications

---

# Conclusion

The project successfully demonstrates a scalable serverless data pipeline using AWS managed services. The solution automates data ingestion, cleansing, transformation, metadata creation, monitoring, and scheduling, making it suitable for modern cloud-based data engineering workflows.

---

# Author

**Shubham Kumar Jha**