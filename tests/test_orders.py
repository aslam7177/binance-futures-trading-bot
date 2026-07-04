import unittest
from unittest.mock import MagicMock, patch

from binance.exceptions import BinanceAPIException
from bot.orders import OrderManager


class TestOrderManager(unittest.TestCase):
    def setUp(self):
        # Patch BinanceClient so no real network calls happen during tests
        patcher = patch("bot.orders.BinanceClient")
        self.mock_client_class = patcher.start()
        self.addCleanup(patcher.stop)

        self.mock_client_instance = MagicMock()
        self.mock_client_class.return_value.get_client.return_value = self.mock_client_instance

        self.manager = OrderManager()

    def test_place_market_order_calls_api_correctly(self):
        self.mock_client_instance.futures_create_order.return_value = {
            "orderId": 123,
            "status": "NEW",
        }

        response = self.manager.place_market_order("BTCUSDT", "BUY", 0.001)

        self.mock_client_instance.futures_create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="BUY",
            type="MARKET",
            quantity=0.001,
        )
        self.assertEqual(response["orderId"], 123)

    def test_place_limit_order_calls_api_correctly(self):
        self.mock_client_instance.futures_create_order.return_value = {
            "orderId": 456,
            "status": "NEW",
        }

        response = self.manager.place_limit_order("BTCUSDT", "SELL", 0.001, 70000)

        self.mock_client_instance.futures_create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="SELL",
            type="LIMIT",
            quantity=0.001,
            price=70000,
            timeInForce="GTC",
        )
        self.assertEqual(response["orderId"], 456)

    def test_market_order_raises_on_api_exception(self):
        self.mock_client_instance.futures_create_order.side_effect = BinanceAPIException(
            response=MagicMock(text='{"code": -1000, "msg": "error"}'),
            status_code=400,
            text='{"code": -1000, "msg": "error"}',
        )

        with self.assertRaises(BinanceAPIException):
            self.manager.place_market_order("BTCUSDT", "BUY", 0.001)


if __name__ == "__main__":
    unittest.main()