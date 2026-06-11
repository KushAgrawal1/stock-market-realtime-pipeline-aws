#!/bin/bash
# AWS Infrastructure Setup for Stock Market Real-Time Pipeline
# Region: eu-west-2 (London)

# 1. Create Kinesis stream
aws kinesis create-stream \
  --stream-name stock-data-stream \
  --shard-count 1 \
  --region eu-west-2
# 2. Create S3 buckets
aws s3 mb s3://YOUR-RAW-BUCKET --region eu-west-2
aws s3 mb s3://YOUR-RESULTS-BUCKET --region eu-west-2
# 3. Create DynamoDB table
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
# 4. Create SNS topic
aws sns create-topic \
  --name stock-alerts \
  --region eu-west-2
# 5. Deploy ingest Lambda
cd lambda_ingest
zip function.zip handler.py
aws lambda create-function \
  --function-name stock-ingest \
  --runtime python3.11 \
  --role arn:aws:iam::YOUR-ACCOUNT-ID:role/stock-pipeline-lambda-role \
  --handler handler.lambda_handler \
  --zip-file fileb://function.zip \
  --region eu-west-2
# 6. Connect Kinesis to Lambda
aws lambda create-event-source-mapping \
  --function-name stock-ingest \
  --event-source-arn arn:aws:kinesis:eu-west-2:YOUR-ACCOUNT-ID:stream/stock-data-stream \
  --batch-size 10 \
  --starting-position LATEST \
  --region eu-west-2
# 7. Deploy signals Lambda
cd ../lambda_signals
zip function.zip handler.py
aws lambda create-function \
  --function-name stock-signals \
  --runtime python3.11 \
  --role arn:aws:iam::YOUR-ACCOUNT-ID:role/stock-pipeline-lambda-role \
  --handler handler.lambda_handler \
  --zip-file fileb://function.zip \
  --region eu-west-2
# 8. Schedule signals Lambda every 5 minutes
aws events put-rule \
  --name stock-signals-schedule \
  --schedule-expression "rate(5 minutes)" \
  --state ENABLED \
  --region eu-west-2

aws events put-targets \
  --rule stock-signals-schedule \
  --targets "Id=1,Arn=arn:aws:lambda:eu-west-2:YOUR-ACCOUNT-ID:function:stock-signals" \
  --region eu-west-2
