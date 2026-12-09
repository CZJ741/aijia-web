# backend/services/income_service.py
"""
年收入统一处理服务。

约定：
- 数据库与接口统一使用「万元/年」，保留一位小数（Decimal）。
- 前端只传数值，不再传区间或自由文本。
- 文本提取、历史区间数据等非规范输入，统一在这里折算成数值，业务代码不各自解析。
"""
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

MAX_INCOME = Decimal('100000')  # 万元/年上限，防止明显误填
_ONE_DECIMAL = Decimal('0.1')

# 筛选档位 -> (下限含, 上限不含, None 表示无界)
INCOME_BANDS = (
    ('3万以下', None, Decimal('3')),
    ('3-5万', Decimal('3'), Decimal('5')),
    ('5-10万', Decimal('5'), Decimal('10')),
    ('10-20万', Decimal('10'), Decimal('20')),
    ('20-30万', Decimal('20'), Decimal('30')),
    ('30-50万', Decimal('30'), Decimal('50')),
    ('50万以上', Decimal('50'), None),
)

# 口语化金额，按「元/月」理解
_COLLOQUIAL_MONTHLY = {
    '三四千': 3500,
    '四五千': 4500,
    '五六千': 5500,
    '七八千': 7500,
    '八九千': 8500,
}


class IncomeValueError(ValueError):
    """年收入无法识别或超出合理范围"""


def parse_income(value, *, allow_empty=True, allow_text=True):
    """
    把任意来源的年收入统一转成万元数值（Decimal，一位小数）。

    - None / 空串：返回 None（allow_empty=False 时抛错）
    - 数值类型：按万元直接采用（接口契约）
    - 字符串：allow_text=False 时只接受纯数字；否则识别 万/w/千/元/月薪/年薪/区间 等写法后折算
    """
    if value is None:
        if allow_empty:
            return None
        raise IncomeValueError('年收入不能为空')
    if isinstance(value, bool):
        raise IncomeValueError('年收入格式不正确')
    if isinstance(value, (int, float, Decimal)):
        return _validate(Decimal(str(value)))

    if not isinstance(value, str):
        raise IncomeValueError('年收入格式不正确')

    text = value.strip()
    if not text:
        if allow_empty:
            return None
        raise IncomeValueError('年收入不能为空')

    if not allow_text:
        if not re.fullmatch(r'\d+(?:\.\d+)?', text):
            raise IncomeValueError('年收入格式不正确')
        return _validate(Decimal(text))

    return _validate(_parse_text(text))


def _parse_text(text):
    text = re.sub(r'\s+', '', text).replace(',', '').replace('，', '')

    for word, monthly_yuan in _COLLOQUIAL_MONTHLY.items():
        if word in text:
            return Decimal(monthly_yuan) * 12 / Decimal('10000')

    nums = [Decimal(n) for n in re.findall(r'\d+(?:\.\d+)?', text)]
    if not nums:
        raise IncomeValueError('年收入格式不正确')

    is_range = len(nums) >= 2 and re.search(r'[-~～到至]', text)
    amount = (nums[0] + nums[1]) / 2 if is_range else nums[0]

    monthly = '月' in text
    has_wan = '万' in text or re.search(r'[wW]', text) is not None
    has_k = re.search(r'[kK]', text) is not None
    has_qian = '千' in text
    has_yuan = '元' in text or '块' in text

    if has_wan:
        annual_wan = amount
    elif has_k:
        # 招聘语境下 k 默认指月薪千元
        annual_wan = amount * Decimal('0.1')
        monthly = True
    elif has_qian:
        annual_wan = amount * Decimal('0.1')
    elif has_yuan or amount >= 1000:
        annual_wan = amount / Decimal('10000')
    else:
        # 裸数字按「万元/年」理解（与接口契约一致）
        annual_wan = amount

    if monthly:
        annual_wan *= 12
    return annual_wan


def _validate(annual_wan):
    try:
        annual_wan = Decimal(annual_wan)
    except (InvalidOperation, TypeError, ValueError):
        raise IncomeValueError('年收入格式不正确')
    if annual_wan < 0:
        raise IncomeValueError('年收入不能为负数')
    if annual_wan > MAX_INCOME:
        raise IncomeValueError('年收入超出合理范围')
    return annual_wan.quantize(_ONE_DECIMAL, rounding=ROUND_HALF_UP)


def coerce_income(value):
    """宽松转换：无法识别时返回 None，用于文本提取等非强校验场景"""
    try:
        return parse_income(value)
    except IncomeValueError:
        return None


def format_income(value):
    """数值 -> 展示文本，如 12 -> '12万'、12.5 -> '12.5万'；空值返回 ''"""
    if value is None or value == '':
        return ''
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return ''
    text = format(amount.normalize(), 'f')
    return f'{text}万'


def income_band_range(label):
    """筛选档位 -> (下限, 上限)，None 表示无界；不是档位时返回 None"""
    if not label:
        return None
    for name, low, high in INCOME_BANDS:
        if label == name:
            return low, high
    return None
