"""
Handles Binance Futures order placement.
"""

from binance.exceptions import BinanceAPIException

from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger()


class OrderManager:
    """Places MARKET and LIMIT orders."""

    def __init__(self):
        self.client = BinanceClient().get_client()

    def place_market_order(self, symbol: str, side: str, quantity: float):
        try:
            logger.info(
                f"MARKET Order Request | Symbol={symbol}, Side={side}, Quantity={quantity}"
            )

            response = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity,
            )

            logger.info(f"MARKET Order Response | {response}")

            return response

        except BinanceAPIException as e:
            logger.error(f"MARKET Order Failed | {e}")
            raise

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
    ):
        try:
            logger.info(
                f"LIMIT Order Request | Symbol={symbol}, Side={side}, Quantity={quantity}, Price={price}"
            )

            response = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                quantity=quantity,
                price=price,
                timeInForce="GTC",
            )

            logger.info(f"LIMIT Order Response | {response}")

            return response

        except BinanceAPIException as e:
            logger.error(f"LIMIT Order Failed | {e}")
            raise
    def place_stop_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_price: float,
    ):
        try:
            logger.info(
                f"STOP_MARKET Order Request | Symbol={symbol}, Side={side}, "
                f"Quantity={quantity}, StopPrice={stop_price}"
            )

            response = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type="STOP_MARKET",
                quantity=quantity,
                stopPrice=stop_price,
            )

            logger.info(f"STOP_MARKET Order Response | {response}")

            return response

        except BinanceAPIException as e:
            logger.error(f"STOP_MARKET Order Failed | {e}")
            raise