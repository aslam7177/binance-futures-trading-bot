"""
Validates user inputs for the trading bot.
"""

import re

VALID_SIDES = [
    "BUY",
    "SELL",
]

VALID_ORDER_TYPES = [
    "MARKET",
    "LIMIT",
    "STOP_MARKET",
]

# Accepts any uppercase alphanumeric symbol of reasonable length,
# e.g. BTCUSDT, ETHUSDT, SOLUSDT — actual existence is validated by
# the Binance API itself when the order is placed.
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def validate_symbol(symbol: str) -> str:
    symbol = symbol.upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol format: '{symbol}'. Expected format like BTCUSDT."
        )

    return symbol


def validate_side(side: str) -> str:
    side = side.upper()

    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side. Choose BUY or SELL."
        )

    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type. Choose MARKET or LIMIT."
        )

    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")

    return quantity


def validate_price(price: float) -> float:
    if price <= 0:
        raise ValueError("Price must be greater than 0.")

    return price

def validate_stop_price(stop_price: float) -> float:
    if stop_price <= 0:
        raise ValueError("Stop price must be greater than 0.")

    return stop_price