
import unittest
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
)


class TestValidators(unittest.TestCase):
    def test_valid_symbol(self):
        self.assertEqual(validate_symbol("btcusdt"), "BTCUSDT")

    def test_valid_symbol_any_pair(self):
        self.assertEqual(validate_symbol("solusdt"), "SOLUSDT")

    def test_invalid_symbol_too_short_raises(self):
        with self.assertRaises(ValueError):
            validate_symbol("BTC")

    def test_invalid_symbol_bad_characters_raises(self):
        with self.assertRaises(ValueError):
            validate_symbol("BTC-USDT")

    def test_valid_side(self):
        self.assertEqual(validate_side("buy"), "BUY")

    def test_invalid_side_raises(self):
        with self.assertRaises(ValueError):
            validate_side("HOLD")

    def test_valid_order_type(self):
        self.assertEqual(validate_order_type("market"), "MARKET")

    def test_invalid_order_type_raises(self):
        with self.assertRaises(ValueError):
            validate_order_type("STOP")

    def test_quantity_must_be_positive(self):
        with self.assertRaises(ValueError):
            validate_quantity(-1)

    def test_valid_quantity(self):
        self.assertEqual(validate_quantity(0.01), 0.01)

    def test_price_must_be_positive(self):
        with self.assertRaises(ValueError):
            validate_price(-100)

    def test_valid_price(self):
        self.assertEqual(validate_price(70000), 70000)


if __name__ == "__main__":
    unittest.main()