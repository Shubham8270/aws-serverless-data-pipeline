# Retail Serverless Data Pipeline — AWS

An end-to-end **serverless ETL pipeline** for retail sales data, built entirely through the **AWS Management Console** (no Infrastructure-as-Code). Raw sales data lands in S3, gets validated, cleansed, transformed, cataloged, and made queryable via Athena — with automated monitoring, alarms, notifications, and a scheduled daily orchestration workflow layered on top.

**Region:** `ap-south-1` (Asia Pacific — Mumbai) · **Account resource prefix:** `retail-`

---

## 📌 Overview

This project simulates a real-world retail analytics pipeline: a sales CSV file is dropped into a "landing zone," and from there the pipeline automatically validates, cleans, enriches, catalogs, and exposes the data for SQL querying — with failure alerts sent by email if anything breaks along the way.

It was built as a hands-on learning project to cover the full serverless data engineering lifecycle in AWS: **ingestion → cleansing → transformation → cataloging → orchestration → monitoring → notification**, using only console-driven configuration (Lambda, Glue, S3, CloudWatch, SNS, and EventBridge).

---

## 🏗️ Architecture

![Pipeline Workflow](screenshots/29-Retail-Data-Pipeline-Workflow.png)

### Data flow (S3 storage zones)

All data lives in a single bucket, `retail-pipeline-691529316572`, organized into four zones:

```
landing/   →   raw/   →   processed/   →   curated/
 (upload)      (validated)  (cleansed)      (transformed)
```

| # | Stage | Service | What happens | Reads from | Writes to |
|---|-------|---------|--------------|------------|-----------|
| 1 | **Ingestion & Validation** | Lambda (`retail-file-validator`) | S3 `landing/` upload triggers a Lambda that checks the file extension and copies valid files forward | `landing/` | `raw/` |
| 2 | **Trigger** | Lambda (`glue1-trigger-lambda`) | New object in `raw/` starts the Glue cleansing job | `raw/` (event) | — |
| 3 | **Cleansing** | Glue Job (`retail-cleansing-job`) | Spark ETL job cleans the raw CSV and converts it to Parquet | `raw/` | `processed/` |
| 4 | **Transformation** | Glue Job (`retail-transformation-job`) | Adds derived business columns (tax, category, year/month) | `processed/` | `curated/` |
| 5 | **Cataloging** | Glue Crawler (`retail-curated-crawler`) + Glue Database (`retail_curated_db`) | Crawls `curated/` and registers the schema in the Data Catalog | `curated/` | Data Catalog table `curated` |
| 6 | **Querying** | Amazon Athena | SQL queries run directly against the cataloged curated table | Data Catalog | Query results |
| 7 | **Orchestration** | Glue Workflow + EventBridge Scheduler | Daily scheduled run chains the jobs and crawler together | — | — |
| 8 | **Monitoring** | CloudWatch (Log Groups + Alarms) | Tracks Lambda/Glue execution and errors | Logs/metrics | Alarm state |
| 9 | **Notification** | SNS + EventBridge | Emails an alert when a Lambda or Glue job fails | Alarm/state change | Subscriber inbox |

---

## 🧰 Tech Stack

| Service | Role in this project |
|---|---|
| **Amazon S3** | Multi-zone data lake (`landing/ → raw/ → processed/ → curated/`) |
| **AWS Lambda** | File validation/routing (`retail-file-validator`) and Glue job triggering (`glue1-trigger-lambda`) |
| **AWS Glue (Spark ETL)** | Cleansing and transformation jobs, Crawler, Data Catalog, Workflow orchestration |
| **Amazon Athena** | Ad-hoc SQL querying of the curated dataset |
| **Amazon CloudWatch** | Log groups for every component + alarms on Lambda/Glue failures |
| **Amazon SNS** | Email alerting on pipeline failures |
| **Amazon EventBridge** | Glue job state-change rule + daily schedule trigger for the orchestration workflow |
| **IAM** | Custom execution roles per service |

> Everything above was provisioned by hand in the AWS Console — there is no CloudFormation/CDK/Terraform in this project (see [Known Limitations](#-known-limitations--security-notes)).

---

## 📁 Repository Structure

```
aws-serverless-data-pipeline/
├── architecture/      # High-level design notes / exported architecture diagram
├── dataset/           # Sample input dataset (sales-data-sample(final).csv)
├── diagrams/           # Workflow / orchestration diagrams
├── documentation/      # Detailed step-by-step build reference & write-ups
├── glue/               # Glue ETL job scripts (cleansing + transformation)
├── lambda/             # Lambda function source (retail-file-validator, glue1-trigger-lambda)
├── reports/            # Query outputs / pipeline run reports
├── screenshots/        # Numbered console screenshots documenting every step (01–29)
├── README.md
└── .gitignore
```

---

## 🔎 Pipeline Walkthrough

### 1. Storage Layer Setup (S3)

The bucket `retail-pipeline-691529316572` is organized into four top-level prefixes that represent each stage of the pipeline: `curated/`, `landing/`, `processed/`, `raw/`.

![S3 storage layers](screenshots/01-s3-storage-layers.png.png)

### 2. IAM Roles & Permissions

Three custom roles drive the pipeline:

| Role | Trusted service | Used by |
|---|---|---|
| `retail-lambda-execution-role` | Lambda | `retail-file-validator` |
| `glue1-trigger-lambda-role-s9dz2j6r` | Lambda | `glue1-trigger-lambda` |
| `retail-glue-service-role` | Glue | `retail-cleansing-job`, `retail-transformation-job`, `retail-curated-crawler` |

![IAM roles](screenshots/02-iam-roles.png.png)

> ⚠️ For speed during the build, the console user itself operated with **AdministratorAccess** rather than these scoped roles being layered under a least-privilege developer identity. This is flagged under [Known Limitations](#-known-limitations--security-notes).

### 3. Ingestion & Validation — `retail-file-validator` (Lambda)

Triggered by an **S3 event** whenever a new object lands in `landing/`. The function validates the file extension against an allow-list and copies valid files into `raw/`.

![Lambda overview](screenshots/03-lambda-overview.png.png)
![Lambda code](screenshots/04-lambda-code.png.png)

**Configuration:** 128 MB memory, 30s timeout, 512 MB ephemeral storage.
**Environment variables:** `RAW_BUCKET = retail-pipeline-691529316572`, `RAW_PREFIX = raw/`, `VALID_EXTENSIONS = ('.csv', '.parquet')`

![Lambda general configuration](screenshots/05-lambda-general-configuration.png.png)
![Lambda S3 trigger](screenshots/06-lambda-s3-trigger.png.png)

**Proof of execution:** `sales-data-sample(final).csv` uploaded to `landing/`, validated, and copied into `raw/`:

![File copied to raw](screenshots/07-file-copied-to-raw.png.png)
![Lambda CloudWatch success](screenshots/08-lambda-cloudwatch-success.png.png)

A second Lambda, **`glue1-trigger-lambda`**, sits behind an S3 event on `raw/` and is responsible for kicking off the cleansing Glue job (`retail-cleansing-job`) via the Glue API — inferred from its IAM role and its dedicated `/aws/lambda/glue1-trigger-lambda` log group, since it wasn't documented with its own code screenshot.

### 4. Cleansing — `retail-cleansing-job` (Glue)

A Spark ETL job (Glue 4.0 / Spark 3.3 / Python 3, `G.1X` workers × 2, no auto-scaling) that reads from `raw/`, cleans the data, and writes it out as Parquet to `processed/`.

![Glue cleansing job configuration](screenshots/09-glue-cleansing-job-configuration.png.png)
![Glue cleansing script](screenshots/10-glue-cleansing-script.png.png)

**Run result:** Succeeded in **59 seconds** using 2 DPUs.

![Glue cleansing run success](screenshots/11-glue-cleansing-run-success.png.png)
![Processed parquet files](screenshots/12-processed-parquet-files.png.png)

### 5. Transformation — `retail-transformation-job` (Glue)

Reads the cleansed Parquet from `processed/` and adds derived, business-ready columns before writing to `curated/`:

- `total_sales_with_tax` = `round(sales_amount * 1.18, 2)` (18% tax applied)
- `sales_category` = `High` (≥1000) / `Medium` (≥500) / `Low` (bucketed from `sales_amount`)
- `order_year`, `order_month` — extracted from `order_date` (prepped for future partitioning)

![Glue transformation job configuration](screenshots/13-glue-transformation-job-configuration.png.png)
![Glue transformation script](screenshots/14-glue-transformation-script.png.png)

**Run result:** Succeeded in **1 minute 9 seconds** using 2 DPUs.

![Glue transformation run success](screenshots/15-glue-transformation-run-success.png.png)
![Curated parquet files](screenshots/16-curated-parquet-files.png.png)

### 6. Cataloging — Glue Database, Crawler & Athena

A Glue database `retail_curated_db` holds the catalog, and the crawler `retail-curated-crawler` scans `curated/` to register the schema as a table (`curated`).

![Glue database created](screenshots/17-glue-database-created.png.png)
![Glue crawler created](screenshots/18-glue-crawler-created.png.png)
![Glue crawler run success](screenshots/19-glue-crawler-run-success.png.png)
![Glue Data Catalog table](screenshots/20-glue-data-catalog-table.png.png)

The curated table was then queried directly in **Amazon Athena** — 10 rows returned, 772 ms runtime, 608 KB scanned, confirming the table is fully queryable end-to-end.

### 7. Orchestration & Scheduling

Two scheduling/orchestration mechanisms are layered on top of the event-driven flow described above:

- **Glue Workflow** (visual): a `daily_trigger` schedule fires `retail-transformation-job`, which on success triggers `retail-cleansing-job`, which on success triggers `retail-curated-crawler` — giving a repeatable, fully-automated daily run of the whole pipeline (see the architecture diagram at the top of this README).
- **EventBridge rule** `retail-glue-job-state-change-rule`: listens for Glue job state-change events (e.g. `FAILED`) and routes them toward the notification path described below.

> 📝 **Note:** the Glue Workflow's node order runs `retail-transformation-job` *before* `retail-cleansing-job`, which is the reverse of the actual data dependency (cleansing must produce `processed/` before transformation can read it). Worth double-checking the trigger conditions in the Glue Workflow console if this wasn't intentional — it's the kind of thing that's easy to get right on the individual jobs but miss when wiring up the workflow triggers.

### 8. Monitoring — CloudWatch

Every Lambda and Glue component logs to its own log group, and two alarms watch for failures:

![CloudWatch log groups](screenshots/21-cloudwatch-log-groups.png.png)

| Alarm | Watches |
|---|---|
| `retail-lambda-failure-alarm` | `retail-file-validator` errors |
| `retail-glue-job-failure-alarm` | Glue job failures |

![Lambda failure alarm](screenshots/22-lambda-failure-alarm.png.png)
![Glue job failure alarm](screenshots/23-glue-job-failure-alarm.png.png)

Both alarms initially show **"Insufficient data"** right after creation — expected, since CloudWatch needs a few evaluation periods of metric data before it can report `OK`/`ALARM`, and no failures have occurred yet.

### 9. Notifications — SNS + EventBridge

An SNS topic, `retail-pipeline-notifications`, receives failure notifications from both CloudWatch Alarms and the EventBridge Glue state-change rule, and forwards them by email.

![SNS topic created](screenshots/24-sns-topic-created.png.png)
![SNS email confirmed](screenshots/25-sns-email-confirmed.png.png)
![CloudWatch alarms with SNS](screenshots/26-cloudwatch-alarms-with-sns.png.png)
![EventBridge Glue state rule](screenshots/27-eventbridge-glue-state-rule.png.png)

**End-to-end proof:** a real alert email was received in the subscriber inbox, confirming the CloudWatch → SNS → Email chain works.

![SNS alert email](screenshots/28-sns-alert-email.png)

---

## 📊 Dataset

**File:** `sales-data-sample(final).csv` (~2.7 MB), uploaded to `landing/`.

Columns confirmed via the Athena query results (curated table) include:
`order_date`, `category`, `branch_name`, `country`, `customer_name`, `discount`, `sales_amount` — plus the derived columns added during transformation: `total_sales_with_tax`, `sales_category`, `order_year`, `order_month`.

---

## ✅ Verified End-to-End Results

| Job / Component | Status | Duration | Capacity |
|---|---|---|---|
| `retail-file-validator` (Lambda) | ✅ Succeeded | Sub-second | — |
| `retail-cleansing-job` (Glue) | ✅ Succeeded | 59s | 2 DPUs (G.1X) |
| `retail-transformation-job` (Glue) | ✅ Succeeded | 1m 9s | 2 DPUs (G.1X) |
| `retail-curated-crawler` (Glue) | ✅ Succeeded | — | 1 table created |
| Athena query on `curated` table | ✅ Completed | 772 ms | 608 KB scanned |
| SNS email alert | ✅ Delivered | — | — |

---

## ⚠️ Known Limitations & Security Notes

- **IAM:** the console user operated with `AdministratorAccess` during the build, for speed. This should be scoped down to least-privilege roles (the individual service roles like `retail-glue-service-role` are already scoped correctly — it's the human operator's own permissions that are broader than they need to be long-term).
- **No Infrastructure-as-Code:** every resource was created by hand in the console. This makes the setup fast to build but hard to reproduce, version, or tear down cleanly — a redeploy today requires manually repeating every step in this README.
- **No automated testing or CI/CD** for the Lambda or Glue scripts.
- **Glue Workflow ordering:** see the note in the [Orchestration](#7-orchestration--scheduling) section above — the visual trigger order doesn't match the raw→processed→curated data dependency and is worth re-checking.

---

## 🚀 Future Improvements

- Replace `AdministratorAccess` with a least-privilege IAM policy scoped to the exact S3/Glue/Lambda/SNS/CloudWatch actions this pipeline needs
- Migrate the console setup to Infrastructure-as-Code (Terraform or AWS CDK) for reproducibility
- Partition the curated table by `order_year` / `order_month` (columns are already prepared for this)
- Add AWS Glue Data Quality rules to catch bad records before they reach `curated/`
- Add a dead-letter queue for the Lambda functions
- Verify and correct the Glue Workflow's trigger ordering
- Set up CI/CD to deploy Glue script changes automatically

---

## 📸 Screenshot Index

| # | File | What it shows |
|---|---|---|
| 01 | `01-s3-storage-layers.png` | S3 bucket with landing/raw/processed/curated zones |
| 02 | `02-iam-roles.png` | IAM roles created for Lambda and Glue |
| 03 | `03-lambda-overview.png` | `retail-file-validator` function overview |
| 04 | `04-lambda-code.png` | Validation & copy logic (Python) |
| 05 | `05-lambda-general-configuration.png` | Memory/timeout/storage settings |
| 06 | `06-lambda-s3-trigger.png` | S3 trigger wiring |
| 07 | `07-file-copied-to-raw.png` | Sample file successfully copied to `raw/` |
| 08 | `08-lambda-cloudwatch-success.png` | CloudWatch logs showing a successful run |
| 09 | `09-glue-cleansing-job-configuration.png` | `retail-cleansing-job` job settings |
| 10 | `10-glue-cleansing-script.png` | Cleansing job Spark script |
| 11 | `11-glue-cleansing-run-success.png` | Cleansing job run — succeeded in 59s |
| 12 | `12-processed-parquet-files.png` | Output Parquet files in `processed/` |
| 13 | `13-glue-transformation-job-configuration.png` | `retail-transformation-job` job settings |
| 14 | `14-glue-transformation-script.png` | Transformation logic (tax, category, year/month) |
| 15 | `15-glue-transformation-run-success.png` | Transformation job run — succeeded in 1m9s |
| 16 | `16-curated-parquet-files.png` | Output Parquet files in `curated/` |
| 17 | `17-glue-database-created.png` | `retail_curated_db` created |
| 18 | `18-glue-crawler-created.png` | `retail-curated-crawler` details |
| 19 | `19-glue-crawler-run-success.png` | Crawler run succeeded, table created |
| 20 | `20-glue-data-catalog-table.png` | Athena view of the cataloged `curated` table & query results |
| 21 | `21-cloudwatch-log-groups.png` | All Lambda/Glue log groups |
| 22 | `22-lambda-failure-alarm.png` | `retail-lambda-failure-alarm` created |
| 23 | `23-glue-job-failure-alarm.png` | `retail-glue-job-failure-alarm` created |
| 24 | `24-sns-topic-created.png` | `retail-pipeline-notifications` SNS topic |
| 25 | `25-sns-email-confirmed.png` | Email subscription confirmed |
| 26 | `26-cloudwatch-alarms-with-sns.png` | Alarms wired to SNS ("Actions enabled") |
| 27 | `27-eventbridge-glue-state-rule.png` | `retail-glue-job-state-change-rule` |
| 28 | `28-sns-alert-email.png` | Real alert email received |
| 29 | `29-Retail-Data-Pipeline-Workflow.png` | Full orchestration workflow diagram |

---

## 👤 Author

**Shubham** — built as a hands-on AWS serverless data engineering project.
