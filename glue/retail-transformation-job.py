import sys
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job

from pyspark.sql.functions import (
    col,
    round,
    when,
    year,
    month,
    to_date
)

# Initialize Glue Job
args = getResolvedOptions(sys.argv, ['JOB_NAME'])

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session

job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# S3 Paths
PROCESSED_PATH = "s3://retail-pipeline-691529316572/processed/"
CURATED_PATH = "s3://retail-pipeline-691529316572/curated/"

# Read Processed Data
df = spark.read.parquet(PROCESSED_PATH)

# Business Transformations
df_transformed = (

    df

    # Add 18% GST
    .withColumn(
        "total_sales_with_tax",
        round(col("sales_amount") * 1.18, 2)
    )

    # Sales Category
    .withColumn(
        "sales_category",
        when(col("sales_amount") >= 10000, "High")
        .when(col("sales_amount") >= 5000, "Medium")
        .otherwise("Low")
    )

    # Partition Columns
    .withColumn(
        "order_year",
        year(to_date(col("order_date")))
    )

    .withColumn(
        "order_month",
        month(to_date(col("order_date")))
    )

)

# Write Curated Data
(
    df_transformed.write
    .mode("overwrite")
    .option("compression", "snappy")
    .partitionBy("order_year", "order_month")
    .parquet(CURATED_PATH)
)

job.commit()