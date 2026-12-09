import sys
import unittest
from pathlib import Path
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.income_service import (
    IncomeValueError,
    parse_income,
    coerce_income,
    format_income,
    income_band_range,
)
from services.extract_service import extract_key_values


class IncomeParseTests(unittest.TestCase):
    def test_numeric_input_is_wan(self):
        self.assertEqual(parse_income(12), Decimal('12.0'))
        self.assertEqual(parse_income(12.5), Decimal('12.5'))
        self.assertEqual(parse_income('12'), Decimal('12.0'))
        self.assertEqual(parse_income('12.5'), Decimal('12.5'))

    def test_empty(self):
        self.assertIsNone(parse_income(None))
        self.assertIsNone(parse_income(''))
        self.assertIsNone(parse_income('   '))
        with self.assertRaises(IncomeValueError):
            parse_income(None, allow_empty=False)

    def test_wan_suffix(self):
        self.assertEqual(parse_income('12万'), Decimal('12.0'))
        self.assertEqual(parse_income('年薪12万左右'), Decimal('12.0'))
        self.assertEqual(parse_income('年收入 15 万'), Decimal('15.0'))
        self.assertEqual(parse_income('15w'), Decimal('15.0'))

    def test_yuan_amount(self):
        self.assertEqual(parse_income('120000元'), Decimal('12.0'))
        self.assertEqual(parse_income('120000'), Decimal('12.0'))
        # 接口数值按万元理解，传入 120000 视为明显误填
        with self.assertRaises(IncomeValueError):
            parse_income(120000)

    def test_monthly_amounts(self):
        self.assertEqual(parse_income('月薪8000'), Decimal('9.6'))
        self.assertEqual(parse_income('月入1.2万'), Decimal('14.4'))
        self.assertEqual(parse_income('月薪15k'), Decimal('18.0'))
        self.assertEqual(parse_income('七八千'), Decimal('9.0'))
        self.assertEqual(parse_income('年薪15万'), Decimal('15.0'))

    def test_range_midpoint(self):
        self.assertEqual(parse_income('10-20万'), Decimal('15.0'))
        self.assertEqual(parse_income('3万以下'), Decimal('3.0'))
        self.assertEqual(parse_income('50万以上'), Decimal('50.0'))

    def test_invalid(self):
        with self.assertRaises(IncomeValueError):
            parse_income('不知道')
        with self.assertRaises(IncomeValueError):
            parse_income(-5)
        with self.assertRaises(IncomeValueError):
            parse_income(200000)
        self.assertIsNone(coerce_income('不知道'))

    def test_strict_mode_rejects_text(self):
        self.assertEqual(parse_income('12.5', allow_text=False), Decimal('12.5'))
        self.assertEqual(parse_income(12.5, allow_text=False), Decimal('12.5'))
        for text in ('12万', '月薪8000', '10-20万'):
            with self.assertRaises(IncomeValueError):
                parse_income(text, allow_text=False)

    def test_format(self):
        self.assertEqual(format_income(12), '12万')
        self.assertEqual(format_income(Decimal('12.0')), '12万')
        self.assertEqual(format_income(12.5), '12.5万')
        self.assertEqual(format_income(None), '')
        self.assertEqual(format_income(''), '')

    def test_band_range(self):
        self.assertEqual(income_band_range('10-20万'), (Decimal('10'), Decimal('20')))
        self.assertEqual(income_band_range('3万以下'), (None, Decimal('3')))
        self.assertEqual(income_band_range('50万以上'), (Decimal('50'), None))
        self.assertIsNone(income_band_range('随便'))


class IncomeExtractionTests(unittest.TestCase):
    def test_extract_returns_number(self):
        self.assertEqual(extract_key_values('年薪12万').get('income'), 12.0)
        self.assertEqual(extract_key_values('月薪8000').get('income'), 9.6)
        self.assertEqual(extract_key_values('月入1.2万').get('income'), 14.4)
        self.assertEqual(extract_key_values('年收入15万左右').get('income'), 15.0)
        self.assertEqual(extract_key_values('收入：10-20万').get('income'), 15.0)


if __name__ == '__main__':
    unittest.main()
