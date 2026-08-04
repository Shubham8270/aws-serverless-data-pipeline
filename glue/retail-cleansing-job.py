import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job

# Initialize Glue Job
args = getResolvedOptions(sys.argv, ['JOB_NAME'])

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# S3 Paths
RAW_PATH = "s3://retail-pipeline-691529316572/raw/"
PROCESSED_PATH = "s3://retail-pipeline-691529316572/processed/"

MANDATORY_COLUMNS = [
    "order_id",
    "product_name",
    "sales_amount"
]

# Read Raw CSV Files
df = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(RAW_PATH)
)

# Remove duplicate rows
df = df.dropDuplicates()

# Remove rows with null values in mandatory columns
df = df.dropna(subset=MANDATORY_COLUMNS)

# Data Quality Check
row_count = df.count()

if row_count == 0:
    raise Exception("Data quality check failed: No valid records found.")

# Write as Parquet
(
    df.write
    .mode("overwrite")
    .option("compression", "snappy")
    .parquet(PROCESSED_PATH)
)

job.commit()