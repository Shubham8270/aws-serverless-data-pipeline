# AWS Glue ETL Jobs

This repository contains the AWS Glue ETL scripts used in an end-to-end serverless data pipeline. The jobs perform data cleansing and business transformation on retail sales data stored in Amazon S3.

## Repository Structure

```
.
├── retail-cleansing-job.py
├── retail-transformation-job.py
└── README.md
```

---

## Overview

The pipeline consists of two AWS Glue jobs:

1. **Retail Cleansing Job**
   - Reads raw retail sales data from Amazon S3.
   - Removes duplicate records.
   - Removes rows containing missing mandatory values.
   - Converts CSV files into Parquet format.
   - Stores the cleaned data in the Processed zone.

2. **Retail Transformation Job**
   - Reads the cleaned Parquet files.
   - Applies business transformations.
   - Creates additional calculated columns.
   - Partitions the output by year and month.
   - Stores the transformed data in the Curated zone.

---

## Workflow

```
Raw Data (S3)
      │
      ▼
Retail Cleansing Job
      │
      ▼
Processed Data (Parquet)
      │
      ▼
Retail Transformation Job
      │
      ▼
Curated Data (Partitioned Parquet)
```

---

## Files

### retail-cleansing-job.py

This AWS Glue ETL job performs data cleansing.

### Features

- Reads raw CSV data
- Removes duplicate records
- Removes rows with null values in mandatory columns
- Performs a basic data quality check
- Converts data into Parquet format
- Compresses output using Snappy
- Writes cleaned data to the Processed zone

---

### retail-transformation-job.py

This AWS Glue ETL job performs business transformations.

### Features

- Reads processed Parquet files
- Calculates Total Sales including 18% GST
- Categorizes sales into High, Medium, and Low
- Creates Year and Month partition columns
- Writes partitioned Parquet files to the Curated zone
- Uses Snappy compression

---

## Technologies Used

- AWS Glue
- Apache Spark
- PySpark
- Amazon S3
- Parquet
- Snappy Compression

---

## Output

### Cleansing Job

```
Raw CSV
    │
    ▼
Cleaned Parquet
```

### Transformation Job

```
Processed Parquet
        │
        ▼
Curated Parquet
+ total_sales_with_tax
+ sales_category
+ order_year
+ order_month
```

---

## Author

**Shubham Kumar Jha**

AWS Data Engineering Project