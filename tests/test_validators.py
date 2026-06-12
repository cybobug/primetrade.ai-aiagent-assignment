import unittest
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)

class TestValidators(unittest.TestCase):
    def test_validate_symbol(self):
        self.assertEqual(validate_symbol("btcusdt"), "BTCUSDT")
        self.assertEqual(validate_symbol(" ETHUSDT "), "ETHUSDT")
        with self.assertRaises(ValueError):
            validate_symbol("")
        with self.assertRaises(ValueError):
            validate_symbol("BTC-USDT")

    def test_validate_side(self):
        self.assertEqual(validate_side("buy"), "BUY")
        self.assertEqual(validate_side("SELL"), "SELL")
        with self.assertRaises(ValueError):
            validate_side("HOLD")

    def test_validate_order_type(self):
        self.assertEqual(validate_order_type("market"), "MARKET")
        self.assertEqual(validate_order_type("LIMIT"), "LIMIT")
        self.assertEqual(validate_order_type("stop_limit"), "STOP_LIMIT")
        with self.assertRaises(ValueError):
            validate_order_type("OCO")

    def test_validate_quantity(self):
        self.assertEqual(validate_quantity("0.001"), 0.001)
        self.assertEqual(validate_quantity(1.5), 1.5)
        with self.assertRaises(ValueError):
            validate_quantity("-0.1")
        with self.assertRaises(ValueError):
            validate_quantity("abc")

    def test_validate_price(self):
        self.assertEqual(validate_price("60000", "LIMIT"), 60000.0)
        self.assertIsNone(validate_price(None, "MARKET"))
        with self.assertRaises(ValueError):
            validate_price("", "LIMIT")
        with self.assertRaises(ValueError):
            validate_price("60000", "MARKET")

    def test_validate_stop_price(self):
        self.assertEqual(validate_stop_price("65000", "STOP_LIMIT"), 65000.0)
        self.assertIsNone(validate_stop_price(None, "LIMIT"))
        with self.assertRaises(ValueError):
            validate_stop_price("", "STOP_LIMIT")

if __name__ == "__main__":
    unittest.main()
