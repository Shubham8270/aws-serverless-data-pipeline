import boto3
import urllib.parse
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client('s3')

RAW_BUCKET = 'retail-pipeline-691529316572'
RAW_PREFIX = 'raw/'
VALID_EXTENSIONS = ('.csv', '.parquet')


def lambda_handler(event, context):
    for record in event['Records']:
        source_bucket = record['s3']['bucket']['name']
        source_key = urllib.parse.unquote_plus(
            record['s3']['object']['key'], encoding='utf-8'
        )

        logger.info(f"New file detected: s3://{source_bucket}/{source_key}")

        # Validate extension
        if not source_key.lower().endswith(VALID_EXTENSIONS):
            logger.error(f"Rejected — invalid file type: {source_key}")
            raise Exception(f"Invalid file type: {source_key}")

        # Validate file is not empty
        head = s3.head_object(Bucket=source_bucket, Key=source_key)

        if head['ContentLength'] == 0:
            logger.error(f"Rejected — empty file: {source_key}")
            raise Exception(f"Empty file: {source_key}")

        # Copy to Raw folder
        filename = source_key.split('/')[-1]
        destination_key = f"{RAW_PREFIX}{filename}"

        s3.copy_object(
            CopySource={
                'Bucket': source_bucket,
                'Key': source_key
            },
            Bucket=RAW_BUCKET,
            Key=destination_key,
        )

        logger.info(f"Copied to s3://{RAW_BUCKET}/{destination_key}")

    return {
        'statusCode': 200,
        'body': 'File(s) validated and copied to Raw Zone.'
    }