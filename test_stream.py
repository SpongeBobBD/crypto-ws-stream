import csv
import os
import tempfile
import unittest
from unittest.mock import patch
from collections import deque

import stream as s


class TestLogTick(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False)
        self.tmp.close()
        os.unlink(self.tmp.name)  # 删掉，让boot_csv当新文件处理

    def tearDown(self):
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def test_csv_row_written(self):
        with patch("stream.OUTPUT_FILE", self.tmp.name):
            s.boot_csv()
            ts = s.log_tick("BTCUSDT", 67000.5)
            s._csv_file.close()

        with open(self.tmp.name) as f:
            rows = list(csv.reader(f))

        self.assertEqual(rows[0], ["timestamp", "symbol", "price"])
        self.assertEqual(rows[1][1], "BTCUSDT")
        self.assertAlmostEqual(float(rows[1][2]), 67000.5)

    def test_timestamp_format(self):
        with patch("stream.OUTPUT_FILE", self.tmp.name):
            s.boot_csv()
            ts = s.log_tick("ETHUSDT", 3500.0)
            s._csv_file.close()

        self.assertRegex(ts, r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}")

    def test_deque_maxlen(self):
        self.assertEqual(s.btc_prices.maxlen, 60)
        self.assertEqual(s.eth_prices.maxlen, 60)


class TestBootCsv(unittest.TestCase):

    def test_creates_file_with_header(self):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            name = f.name
        os.unlink(name)

        with patch("stream.OUTPUT_FILE", name):
            s.boot_csv()
            s._csv_file.close()

        with open(name) as f:
            first = f.readline().strip()

        self.assertEqual(first, "timestamp,symbol,price")
        os.unlink(name)


if __name__ == "__main__":
    unittest.main()