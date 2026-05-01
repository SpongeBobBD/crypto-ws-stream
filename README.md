# crypto-ws-stream

a little script that connects to binance's websocket feed and pulls live BTC and ETH prices. saves everything to a csv and shows a live chart while it runs.

built this mostly because i wanted to play around with websockets and see how fast the tick data actually comes in. turns out it's pretty fast.

## what it does

- subscribes to `btcusdt@trade` and `ethusdt@trade` on binance
- logs every trade tick to `prices.csv` with timestamp, symbol, price
- plots a live updating chart with the last 60 data points for each coin

## setup

```bash
pip install -r requirements.txt
```

that's it, no api keys needed. binance's public stream doesn't require auth.

## running it

```bash
python stream.py
```

a matplotlib window will pop up alongside the terminal output. ctrl+c to stop, the csv stays after you quit.

sample terminal output:
```
connecting to binance... saving ticks to prices.csv
ctrl+c to stop

  BTC     67,842.10 USDT   14:22:05.312
  ETH      3,521.44 USDT   14:22:05.489
  BTC     67,839.00 USDT   14:22:06.101
```

## tests

```bash
python -m pytest test_stream.py -v
```

covers csv writing, timestamp format, and deque limits.

## notes

- the chart refreshes every second, not every tick — so it's readable even when volume spikes
- `prices.csv` appends on each run, doesn't overwrite. delete it manually if you want a fresh file
- tested on python 3.10+
