import boto3
import json
import base64
from datetime import datetime

s3       = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table    = dynamodb.Table('StockData')

RAW_BUCKET = 'stock-pipeline-raw-kush'  # replace with yours

def lambda_handler(event, context):
    for record in event['Records']:
        # Kinesis data is base64-encoded
        payload = base64.b64decode(record['kinesis']['data']).decode('utf-8')
        data = json.loads(payload)

        ticker    = data['ticker']
        timestamp = data['timestamp']

        # ── Write raw JSON to S3 ──────────────────────────────
        s3_key = f"raw/{ticker}/{timestamp[:10]}/{timestamp}.json"
        s3.put_object(
            Bucket=RAW_BUCKET,
            Key=s3_key,
            Body=json.dumps(data),
            ContentType='application/json'
        )

        # ── Write to DynamoDB ─────────────────────────────────
        table.put_item(Item={
            'ticker':    ticker,
            'timestamp': timestamp,
            'open':      str(data['open']),
            'high':      str(data['high']),
            'low':       str(data['low']),
            'close':     str(data['close']),
            'volume':    data['volume']
        })

        print(f"Saved {ticker} @ {timestamp}")

    return {'statusCode': 200}