import unittest

from utils.money import cents_to_yuan, yuan_to_cents


class MoneyConversionTests(unittest.TestCase):
    def test_yuan_to_cents_avoids_float_error(self):
        self.assertEqual(yuan_to_cents(0.01), 1)
        self.assertEqual(yuan_to_cents(0.02), 2)
        self.assertEqual(yuan_to_cents('12.34'), 1234)
        self.assertEqual(yuan_to_cents(1), 100)

    def test_yuan_to_cents_rounds_half_up(self):
        self.assertEqual(yuan_to_cents('12.345'), 1235)

    def test_cents_to_yuan(self):
        self.assertEqual(cents_to_yuan(1), 0.01)
        self.assertEqual(cents_to_yuan(100), 1.0)
        self.assertEqual(cents_to_yuan(1234), 12.34)


if __name__ == '__main__':
    unittest.main()
