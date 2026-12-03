from src.lambda_function import lambda_handler

BUCKET = "lakshmipriya-ecom-raw-2026"
event = {"Records": [{"s3": {"bucket": {"name": BUCKET},
                             "object": {"key": "raw/orders_sample.csv"}}}]}
print(lambda_handler(event, None))