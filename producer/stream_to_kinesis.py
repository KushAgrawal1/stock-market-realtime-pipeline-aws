import yfinance as yf
import boto3
import json
import time
from datetime import datetime

kinesis = boto3.client('kinesis', region_name='eu-west-2')
STREAM_NAME = 'stock-data-stream'
TICKERS = ['AAPL', 'TSLA', 'MSFT', 'AMZN']

def fetch_and_stream():
    while True:
        for ticker in TICKERS:
            try:
                stock = yf.Ticker(ticker)
                # get latest 1-minute bar
                hist = stock.history(period='1d', interval='1m')
                if hist.empty:
                    continue

                latest = hist.iloc[-1]
                record = {
                    'ticker':    ticker,
                    'timestamp': datetime.utcnow().isoformat(),
                    'open':      round(float(latest['Open']),   4),
                    'high':      round(float(latest['High']),   4),
                    'low':       round(float(latest['Low']),    4),
                    'close':     round(float(latest['Close']),  4),
                    'volume':    int(latest['Volume'])
                }

                kinesis.put_record(
                    StreamName=STREAM_NAME,
                    Data=json.dumps(record),
                    PartitionKey=ticker   # routes same ticker to same shard
                )
                print(f"Streamed: {record}")

            except Exception as e:
                print(f"Error for {ticker}: {e}")

        time.sleep(60)   # poll every 60 seconds

if __name__ == '__main__':
    fetch_and_stream()