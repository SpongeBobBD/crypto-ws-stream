import asyncio
import json
import unittest
from unittest.mock import AsyncMock, patch, MagicMock
import stream as s

class TestListen(unittest.IsolatedAsyncioTestCase):

    async def test_btc_tick_updates_deque(self):
        fake_msg = json.dumps({
            "data": {"s": "BTCUSDT", "p": "67500.00"}
        })

        mock_ws = AsyncMock()
        mock_ws.recv = AsyncMock(side_effect=[fake_msg, asyncio.CancelledError()])

        with patch("websockets.connect") as mock_connect, \
             patch("stream.boot_csv"), \
             patch("stream.log_tick", return_value="12:00:00.000"):
            mock_connect.return_value.__aenter__ = AsyncMock(return_value=mock_ws)
            mock_connect.return_value.__aexit__ = AsyncMock(return_value=False)

            s.btc_prices.clear()
            s._stop_event.clear()

            try:
                await s.listen()
            except asyncio.CancelledError:
                pass

        self.assertIn(67500.0, s.btc_prices)

if __name__ == "__main__":
    unittest.main()