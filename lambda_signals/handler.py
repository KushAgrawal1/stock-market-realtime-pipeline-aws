import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb', region_name='eu-west-2')
table    = dynamodb.Table('StockData')
sns      = boto3.client('sns', region_name='eu-west-2')

TOPIC_ARN = 'arn:aws:sns:eu-west-2:575036456652:stock-alerts'
TICKERS   = ['AAPL', 'TSLA', 'MSFT', 'AMZN']

def lambda_handler(event, context):
    for ticker in TICKERS:
        response = table.query(
            KeyConditionExpression=Key('ticker').eq(ticker),
            ScanIndexForward=False,
            Limit=20
        )
        items = response['Items']

        if len(items) < 20:
            print(f"Not enough data for {ticker} yet")
            continue

        prices = [float(item['close']) for item in items]
        prices.reverse()

        sma5  = sum(prices[-5:])  / 5
        sma20 = sum(prices[-20:]) / 20
        prev_sma5  = sum(prices[-6:-1]) / 5
        prev_sma20 = sum(prices[-21:-1]) / 20 if len(prices) >= 21 else sma20

        print(f"{ticker} — SMA5: {sma5:.2f}, SMA20: {sma20:.2f}")

        # Golden cross: buy signal
        if prev_sma5 <= prev_sma20 and sma5 > sma20:
            message = (
                f"BUY SIGNAL — {ticker}\n"
                f"SMA-5: {sma5:.2f} crossed ABOVE SMA-20: {sma20:.2f}\n"
                f"Latest close: {prices[-1]:.2f}"
            )
            sns.publish(
                TopicArn=TOPIC_ARN,
                Message=message,
                Subject=f"BUY: {ticker}"
            )
            print(f"BUY alert sent for {ticker}")

        # Death cross: sell signal
        elif prev_sma5 >= prev_sma20 and sma5 < sma20:
            message = (
                f"SELL SIGNAL — {ticker}\n"
                f"SMA-5: {sma5:.2f} crossed BELOW SMA-20: {sma20:.2f}\n"
                f"Latest close: {prices[-1]:.2f}"
            )
            sns.publish(
                TopicArn=TOPIC_ARN,
                Message=message,
                Subject=f"SELL: {ticker}"
            )
            print(f"SELL alert sent for {ticker}")

    return {'statusCode': 200}