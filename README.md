# Stock Market Real-Time Analytics Pipeline on AWS

A fully serverless, real-time stock market data analytics pipeline built on AWS.
Streams live stock data, stores it, runs SQL analytics, and sends automated
buy/sell signal alerts via email.

## Architecture
yfinance API → Python Producer → Kinesis Data Streams → Lambda (ingest)
↓
S3 (raw) + DynamoDB
↓
Lambda (signals) ← EventBridge
SMA-5 vs SMA-20
↓
Amazon SNS
↓
Email Alerts
S3 → Glue Crawler → Glue Catalog → Athena (SQL queries)
## AWS Services Used

| Service | Purpose |
|---------|---------|
| Kinesis Data Streams | Real-time data ingestion pipeline |
| AWS Lambda | Serverless data processing |
| Amazon S3 | Raw data storage (Bronze layer) |
| Amazon DynamoDB | Low-latency processed data lookups |
| AWS Glue | Schema inference and data cataloging |
| Amazon Athena | Serverless SQL analytics on S3 |
| Amazon SNS | Real-time email/SMS alerts |
| Amazon EventBridge | Lambda scheduling (every 5 minutes) |
| AWS IAM | Least-privilege access control |
| Amazon CloudWatch | Logging and monitoring |

## Features

- Streams real-time stock prices for AAPL, TSLA, MSFT, AMZN every 60 seconds
- Automatically processes and stores data in S3 and DynamoDB via Lambda
- Computes SMA-5 and SMA-20 moving averages on live data
- Detects golden cross (buy) and death cross (sell) signals
- Sends instant email alerts via SNS when signals fire
- Supports ad-hoc SQL analysis via Athena on all historical data

## Project Structure
stock-market-realtime-pipeline-aws/
├── producer/
│   └── stream_to_kinesis.py      # Fetches stock data and streams to Kinesis
├── lambda_ingest/
│   └── handler.py                # Kinesis → S3 + DynamoDB
├── lambda_signals/
│   └── handler.py                # SMA crossover detection → SNS alerts
├── athena/
│   └── queries.sql               # Sample analytical queries
├── infrastructure/
│   └── setup.sh                  # AWS CLI setup commands
└── README.md
## Setup Guide

### Prerequisites
- AWS account with IAM user configured
- Python 3.11+
- AWS CLI configured (`aws configure`)

### 1. Clone the repository
```bash
git clone https://github.com/YOUR-USERNAME/stock-market-realtime-pipeline-aws
cd stock-market-realtime-pipeline-aws
```

### 2. Install dependencies
```bash
pip install yfinance boto3 pandas
```

### 3. Create AWS infrastructure
```bash
# Kinesis stream
aws kinesis create-stream --stream-name stock-data-stream --shard-count 1 --region eu-west-2

# S3 buckets
aws s3 mb s3://YOUR-RAW-BUCKET --region eu-west-2
aws s3 mb s3://YOUR-RESULTS-BUCKET --region eu-west-2

# DynamoDB table
aws dynamodb create-table \
  --table-name StockData \
  --attribute-definitions \
      AttributeName=ticker,AttributeType=S \
      AttributeName=timestamp,AttributeType=S \
  --key-schema \
      AttributeName=ticker,KeyType=HASH \
      AttributeName=timestamp,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --region eu-west-2
```

### 4. Deploy Lambda functions
```bash
# Ingest Lambda
cd lambda_ingest && zip function.zip handler.py
aws lambda create-function --function-name stock-ingest ...

# Signals Lambda
cd lambda_signals && zip function.zip handler.py
aws lambda create-function --function-name stock-signals ...
```

### 5. Run the producer
```bash
python producer/stream_to_kinesis.py
```

## Sample Athena Query

```sql
SELECT ticker,
       COUNT(*)                   AS total_records,
       MAX(CAST(close AS DOUBLE)) AS day_high,
       MIN(CAST(close AS DOUBLE)) AS day_low
FROM stock_db.raw
WHERE timestamp LIKE '2026-06-11%'
GROUP BY ticker
ORDER BY ticker;
```

## Signal Logic

- **Buy signal (Golden Cross):** SMA-5 crosses above SMA-20
- **Sell signal (Death Cross):** SMA-5 crosses below SMA-20

## Author

Kush Agarwal — CS Student at University of West London
