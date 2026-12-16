# ecommerce-ingestion-pipeline
Event-driven data pipeline on AWS: S3 upload triggers Lambda to validate orders, split clean and rejected files and send SNS alerts; a Python loader fills a MySQL star schema.
# E-Commerce Order Ingestion Pipeline

# E-Commerce Order Ingestion Pipeline
Event-driven data pipeline on AWS. Order files uploaded to S3 are validated by
Lambda and split into clean and rejected records. A Python loader then loads the
validated data into a MySQL star schema for analytics.

## Architecture

![Pipeline architecture](docs/architecture.png)


Flow:
1. A CSV is uploaded to the S3 `raw/` prefix.
2. The S3 event triggers a Lambda function.
3. Lambda validates every row, writes valid rows to `clean/` and invalid rows to
   `rejected/` (with a `reject_reason` column), and sends an SNS email alert when
   rows are rejected.
4. A separate Python loader (`src/load.py`, run through `run_local_pipeline`) loads
   the validated data into the MySQL star schema.

## Tech stack
Python, pandas, pytest, AWS (S3, Lambda, SNS, IAM, CloudWatch), MySQL, Git

## What it does
- Validates required fields, quantity, price, dates, country codes and duplicate orders
- Records every rule a row breaks in a `reject_reason` column
- Loads data into a star schema (fact_orders + customer, product, country, date dimensions)
- Idempotent loads: re-running a file never creates duplicates (`ON DUPLICATE KEY UPDATE`)
- Least-privilege IAM role for the Lambda function

## How to run locally
1. Create a virtual environment and `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in your MySQL settings
3. `python src/generate_data.py`
4. `python -m pytest -v`
5. `python -m src.run_local_pipeline`

## Design decisions

**Valid and rejected zones instead of deleting bad rows.**
Invalid records are never deleted. Each file is split into `clean/` and `rejected/`
outputs, and every rejected row includes a `reject_reason` column listing the rules
it broke. The original file stays untouched in `raw/`. This keeps the pipeline
auditable, makes problems easy to report back to the data provider, and allows
reprocessing after a rule is fixed.

**Star schema with one row per order.**
The warehouse uses a fact table at the grain of one row per order, plus customer,
product, country and date dimensions. Facts reference surrogate keys, money is stored
as `DECIMAL`, and total amount is a generated column so it cannot drift. This keeps
analytics queries simple (one fact table, a few joins) and fast.

**S3 trigger limited to `raw/`.**
The Lambda function writes its outputs to the same bucket it reads from. An unfiltered
trigger would invoke the function on its own outputs in an endless loop. The trigger is
restricted to the `raw/` prefix and `.csv` suffix, and the handler repeats that check
in code, so the loop is prevented even if the trigger configuration changes.

**Upserts and transactions.**
Loads are idempotent: facts are written with `ON DUPLICATE KEY UPDATE` keyed on order
ID, so retries, re-uploads and re-runs never create duplicates. Each file is loaded in
a single transaction, so a failure rolls back everything and the warehouse never holds
half a file.


## Challenges and what I learned
- pandas read the country code "NA" (Namibia) as missing data; fixed with explicit
  parsing, a validation rule and tests.
- Lambda needed a pandas layer, and the layer had to match the runtime and architecture.


## Screenshots

![S3 raw, clean and rejected zones](docs/images/s3-zones.png)
![Lambda trigger configuration](docs/images/lambda-trigger.png)
![CloudWatch log showing counts](docs/images/cloudwatch-logs.png)


