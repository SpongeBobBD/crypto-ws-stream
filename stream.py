import asyncio
import json
import csv
import os
import signal
import sys
from datetime import datetime
from collections import deque

import websockets
import matplotlib.pyplot as plt
import matplotlib.animation as animation

BINANCE_WS = "wss://stream.binance.com:9443/stream?streams=btcusdt@trade/ethusdt@trade"
OUTPUT_FILE = "prices.csv"

btc_times = deque(maxlen=60)
btc_prices = deque(maxlen=60)
eth_times = deque(maxlen=60)
eth_prices = deque(maxlen=60)

_csv_file = None
_writer = None
_stop_event = asyncio.Event()


def boot_csv():
    global _csv_file, _writer
    fresh = not os.path.exists(OUTPUT_FILE)
    _csv_file = open(OUTPUT_FILE, "a", newline="")
    _writer = csv.writer(_csv_file)
    if fresh:
        _writer.writerow(["timestamp", "symbol", "price"])


def log_tick(symbol, price):
    ts = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]
    _writer.writerow([ts, symbol, price])
    _csv_file.flush()
    return ts


async def listen():
    boot_csv()
    print(f"connecting to binance... saving ticks to {OUTPUT_FILE}")
    print("ctrl+c to stop\n")

    async with websockets.connect(BINANCE_WS, ping_interval=20) as sock:
        while not _stop_event.is_set():
            try:
                raw = await asyncio.wait_for(sock.recv(), timeout=5.0)
            except asyncio.TimeoutError:
                continue

            outer = json.loads(raw)
            data = outer.get("data", {})
            sym = data.get("s", "")
            px = float(data.get("p", 0))

            if px == 0:
                continue

            ts = log_tick(sym, px)

            if sym == "BTCUSDT":
                btc_times.append(ts[-8:])
                btc_prices.append(px)
                print(f"  BTC  {px:>12,.2f} USDT   {ts}")
            elif sym == "ETHUSDT":
                eth_times.append(ts[-8:])
                eth_prices.append(px)
                print(f"  ETH  {px:>12,.2f} USDT   {ts}")


def make_chart():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6))
    fig.suptitle("live crypto prices  (binance)", fontsize=13)

    def tick(_frame):
        for ax in (ax1, ax2):
            ax.cla()

        if btc_prices:
            ax1.plot(list(btc_times), list(btc_prices), color="#f0a500", linewidth=1.4)
            ax1.set_title("BTC/USDT")
            ax1.set_ylabel("price")
            ax1.tick_params(axis="x", labelsize=7, rotation=45)
            ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))

        if eth_prices:
            ax2.plot(list(eth_times), list(eth_prices), color="#627eea", linewidth=1.4)
            ax2.set_title("ETH/USDT")
            ax2.set_ylabel("price")
            ax2.tick_params(axis="x", labelsize=7, rotation=45)
            ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.2f}"))

        plt.tight_layout()

    ani = animation.FuncAnimation(fig, tick, interval=1000, cache_frame_data=False)
    plt.show()
    return ani


def handle_exit(*_):
    print("\nstopping...")
    _stop_event.set()


async def run():
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)

    chart_task = asyncio.get_event_loop().run_in_executor(None, make_chart)
    await listen()
    await chart_task


if __name__ == "__main__":
    asyncio.run(run())
