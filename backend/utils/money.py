# backend/utils/money.py
"""金额单位换算。

约定：数据库与内部计算统一使用「分」（整数），展示层再转「元」。
若要临时切回「元」，只需改这一个文件里的换算函数。
"""
from decimal import Decimal, ROUND_HALF_UP

_CENT = Decimal('100')
_ONE_CENT = Decimal('1')
_TWO_DECIMALS = Decimal('0.01')


def yuan_to_cents(amount):
    """元 -> 分（整数），四舍五入避免浮点误差。"""
    return int((Decimal(str(amount)) * _CENT).quantize(_ONE_CENT, rounding=ROUND_HALF_UP))


def cents_to_yuan(cents):
    """分 -> 元（两位小数），用于展示。"""
    return float((Decimal(int(cents)) / _CENT).quantize(_TWO_DECIMALS, rounding=ROUND_HALF_UP))
