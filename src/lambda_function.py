import logging
import os
import urllib.parse

import boto3
import pandas as pd

from src.validate import validate_orders

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")
sns = boto3.client("sns")
ALERT_TOPIC_ARN = os.environ.get("ALERT_TOPIC_ARN")


def _put_csv(bucket, key, df):
    s3.put_object(Bucket=bucket, Key=key, Body=df.to_csv(index=False).encode("utf-8"))


def process_file(bucket, key):
    filename = key.split("/")[-1]
    obj = s3.get_object(Bucket=bucket, Key=key)
    df = pd.read_csv(obj["Body"], keep_default_na=False, na_values=[""])

    valid, rejected = validate_orders(df)

    if not valid.empty:
        _put_csv(bucket, f"clean/{filename}", valid)
    if not rejected.empty:
        _put_csv(bucket, f"rejected/{filename}", rejected)
        if ALERT_TOPIC_ARN:
            sns.publish(
                TopicArn=ALERT_TOPIC_ARN,
                Subject="Order file had rejected rows",
                Message=f"{filename}: {len(rejected)} rejected, {len(valid)} valid.",
            )

    logger.info("Processed %s: %d valid, %d rejected", key, len(valid), len(rejected))
    return {"file": key, "valid": len(valid), "rejected": len(rejected)}


def lambda_handler(event, context):
    results = []
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        if not (key.startswith("raw/") and key.endswith(".csv")):
            logger.info("Skipping %s", key)
            continue
        results.append(process_file(bucket, key))
    return results