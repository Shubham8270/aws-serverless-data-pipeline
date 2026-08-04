# AWS Lambda File Validation & Copy

This AWS Lambda function is part of an **End-to-End Serverless Data Pipeline** built on AWS. It is responsible for validating files uploaded to the **Landing** zone of an Amazon S3 bucket and moving valid files into the **Raw** zone for downstream ETL processing.

---

## Project Overview

The Lambda function is automatically triggered whenever a new object is uploaded to the **landing/** folder of the S3 bucket. Before allowing the file into the data pipeline, it performs a series of validation checks to ensure data quality.

Only valid CSV and Parquet files are copied into the Raw zone, where they are later processed by AWS Glue.

---

## Features

- Automatically triggered by Amazon S3 Event Notifications
- Supports CSV and Parquet files
- Rejects unsupported file formats
- Rejects empty files
- Copies valid files to the Raw zone
- Generates execution logs in Amazon CloudWatch
- Prevents invalid data from entering the ETL pipeline

---

## AWS Services Used

- AWS Lambda
- Amazon S3
- Amazon CloudWatch
- AWS IAM

---

## Project Structure

```
Landing (S3)
      │
      ▼
S3 Event Notification
      │
      ▼
AWS Lambda
(File Validation)
      │
      ▼
Raw (S3)
      │
      ▼
AWS Glue ETL Job
```

---

## Validation Performed

The function performs the following validations before copying the file:

### 1. File Extension Validation

Allowed formats:

- `.csv`
- `.parquet`

Rejected formats include:

- `.xlsx`
- `.pdf`
- `.txt`
- `.json`

---

### 2. Empty File Validation

The Lambda checks the object's metadata using the S3 `head_object()` API.

If the uploaded file size is **0 bytes**, the file is rejected and the execution stops.

---

## Processing Workflow

1. User uploads a file to the **landing/** folder.
2. Amazon S3 generates an ObjectCreated event.
3. Lambda is triggered automatically.
4. File extension is validated.
5. File size is checked.
6. Valid files are copied to the **raw/** folder.
7. CloudWatch logs are generated.
8. AWS Glue processes the file from the Raw zone.

---

## Configuration

### Destination Bucket

```python
RAW_BUCKET = "retail-pipeline-691529316572"
```

### Destination Folder

```python
RAW_PREFIX = "raw/"
```

### Supported File Types

```python
VALID_EXTENSIONS = (
    ".csv",
    ".parquet"
)
```

---

## Example

### Input

```
landing/sales_data.csv
```

### Output

```
raw/sales_data.csv
```

---

## CloudWatch Logging

The function records the following events:

- New file detected
- Invalid file type
- Empty file detected
- Successful file copy
- Execution status

These logs help monitor the pipeline and troubleshoot failures.

---

## Error Handling

The Lambda raises an exception when:

- An unsupported file type is uploaded.
- An uploaded file is empty.

This prevents invalid datasets from entering the ETL pipeline.

---

## Expected Output

For a valid upload:

```
landing/sales_data.csv
            │
            ▼
Lambda Validation
            │
            ▼
raw/sales_data.csv
```

For an invalid upload:

```
landing/report.pdf
            │
            ▼
Validation Failed
            │
            ▼
Exception Raised
```

---

## Future Enhancements

- Validate file schema before processing
- Check mandatory columns
- Validate file naming conventions
- Scan files for corruption
- Send SNS notifications on validation failure
- Archive rejected files into a separate folder

---

## Author

**Shubham Kumar Jha**

AWS Serverless Data Pipeline Project
