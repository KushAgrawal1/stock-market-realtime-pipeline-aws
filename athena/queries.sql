-- Total records per ticker today
SELECT ticker,
       COUNT(*)                   AS total_records,
       MAX(CAST(close AS DOUBLE)) AS day_high,
       MIN(CAST(close AS DOUBLE)) AS day_low,
       AVG(CAST(close AS DOUBLE)) AS avg_close
FROM stock_db.raw
WHERE timestamp LIKE '2026-06-11%'
GROUP BY ticker
ORDER BY ticker;

-- Latest price per ticker
SELECT ticker, close, timestamp
FROM stock_db.raw
ORDER BY timestamp DESC
LIMIT 10;

-- Price range by hour
SELECT ticker,
       substring(timestamp, 1, 13) AS hour,
       MAX(CAST(close AS DOUBLE))  AS high,
       MIN(CAST(close AS DOUBLE))  AS low
FROM stock_db.raw
GROUP BY ticker, substring(timestamp, 1, 13)
ORDER BY hour DESC;
