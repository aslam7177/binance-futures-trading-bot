"""
Creates and manages the Binance Futures API client.
"""

import os

from binance.client import Client
from dotenv import load_dotenv


class BinanceClient:
    """Wrapper class for the Binance API client."""

    def __init__(self) -> None:
        load_dotenv()

        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key:
            raise ValueError("BINANCE_API_KEY not found in .env")

        if not self.api_secret:
            raise ValueError("BINANCE_API_SECRET not found in .env")

        self.client = Client(
            api_key=self.api_key,
            api_secret=self.api_secret,
            testnet=True,
        )

    def get_client(self) -> Client:
        """Return the initialized Binance client."""
        return self.client

    def get_current_price(self, symbol: str) -> float:
        """Fetch the current mark price for a futures symbol."""
        ticker = self.client.futures_symbol_ticker(symbol=symbol)
        return float(ticker["price"])