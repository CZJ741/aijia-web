# backend/services/notice_fields.py
"""启事字段归一化。

外部请求体（camelCase）、文本提取结果、待审记录都从这里统一转成模型字段，
路由层不再各写一份映射。
"""
import json
import re
from datetime import datetime
from functools import partial

from models import User, PendingNotice
from services.extract_service import extract_key_values
from services.income_service import parse_income, coerce_income

MAX_IMAGES = 9

# 请求体字段 -> 模型属性
_STRING_FIELDS = {
    'name': 'name',
    'nickname': 'nickname',
    'phone': 'phone',
    'gender': 'gender',
    'socialAccount': 'social_account',
    'occupation': 'occupation',
    'education': 'education',
    'remark': 'remark',
    'workCity': 'work_city',
    'housingLocation': 'housing_location',
    'publisherRole': 'publisher_role',
}

# 这些字段传空值时视为「不修改」，避免误把必填信息清空
_BLANK_KEEPS_OLD = {'name', 'phone', 'gender', 'workCity', 'housingLocation', 'publisherRole'}

parse_strict_income = partial(parse_income, allow_text=False)

# 卡片展示样式白名单：letter=信笺启事 / ticket=缘分票券
CARD_STYLES = {'letter', 'ticket'}
DEFAULT_CARD_STYLE = 'ticket'


def to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def to_bool(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ('true', '1', 'yes')


def normalize_images(value):
    """任意输入 -> 图片列表，最多 9 张。"""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (ValueError, TypeError):
            value = []
    if not isinstance(value, list):
        value = []
    return value[:MAX_IMAGES]


def images_to_json(value):
    return json.dumps(normalize_images(value), ensure_ascii=False)


def age_from_birthday(birthday):
    """从生日文本里取年份推算年龄，识别不到返回 0。"""
    match = re.search(r'(\d{4})', str(birthday or ''))
    if not match:
        return 0
    return datetime.now().year - int(match.group(1))


def notice_field_updates(data, *, income_parser=parse_strict_income):
    """请求体 -> {模型属性: 归一化值}，只包含 data 中出现的字段。

    income 无法解析时抛 IncomeValueError，由路由转成 400。
    """
    updates = {}

    for key, attr in _STRING_FIELDS.items():
        if key not in data:
            continue
        raw = data.get(key)
        text = '' if raw is None else str(raw).strip()
        if not text and key in _BLANK_KEEPS_OLD:
            continue
        updates[attr] = text

    if 'age' in data:
        updates['age'] = to_int(data.get('age'))
    elif 'birthday' in data:
        age = age_from_birthday(data.get('birthday'))
        if age > 0:
            updates['age'] = age

    if 'income' in data:
        updates['income'] = income_parser(data.get('income'))
    if 'isPublicSector' in data:
        updates['is_public_sector'] = to_bool(data.get('isPublicSector'))
    if 'height' in data:
        updates['height'] = to_int(data.get('height'))
    if 'weight' in data:
        updates['weight'] = to_int(data.get('weight'))
    if 'images' in data:
        updates['images'] = images_to_json(data.get('images'))

    # 卡片样式：仅接受白名单内的值，非法值忽略（保持原值/默认）
    if 'cardStyle' in data:
        style = str(data.get('cardStyle') or '').strip().lower()
        if style in CARD_STYLES:
            updates['card_style'] = style

    return updates


def apply_notice_field_updates(notice, data, *, income_parser=parse_strict_income):
    """把请求体里的字段补丁应用到已存在的启事对象上。"""
    for attr, value in notice_field_updates(data, income_parser=income_parser).items():
        setattr(notice, attr, value)


def attach_publisher_verification(notices):
    """批量挂载发布人实名状态（一次查询，避免 N+1）。"""
    if not notices:
        return []
    user_ids = {n.user_id for n in notices if n.user_id}
    verified_user_ids = set()
    if user_ids:
        verified_user_ids = {
            u.id for u in User.query.filter(User.id.in_(user_ids), User.is_verified == 1).all()
        }
    return [n.to_dict(is_publisher_verified=(n.user_id in verified_user_ids)) for n in notices]


# ------------------------------------------------------------
# 待审区与文本提取
# ------------------------------------------------------------

def _text(source, key, default=''):
    value = source.get(key)
    return default if value is None else str(value).strip()


def extracted_notice_values(extracted, *, income_parser=coerce_income):
    """文本提取结果（camelCase 字典）-> 模型字段字典，缺省值补齐。"""
    values = {
        'phone': _text(extracted, 'phone'),
        'name': _text(extracted, 'name'),
        'nickname': _text(extracted, 'nickname'),
        'gender': _text(extracted, 'gender'),
        'age': to_int(extracted.get('age')),
        'social_account': _text(extracted, 'socialAccount') or _text(extracted, 'wechat'),
        'occupation': _text(extracted, 'occupation'),
        'income': income_parser(extracted.get('income')),
        'education': _text(extracted, 'education'),
        'is_public_sector': to_bool(extracted.get('isPublicSector', False)),
        'height': to_int(extracted.get('height')),
        'weight': to_int(extracted.get('weight')),
        'publisher_role': _text(extracted, 'publisherRole') or '本人',
        'work_city': _text(extracted, 'workCity'),
        'housing_location': _text(extracted, 'housingLocation'),
        'images': images_to_json(extracted.get('images')),
        'remark': _text(extracted, 'remark'),
    }
    return values


def pending_from_item(item_data, channel_name=None):
    """外部推送的单条数据 -> PendingNotice，无法解析时返回 None。"""
    if isinstance(item_data, str):
        raw_str = item_data
        extracted = extract_key_values(item_data)
    elif isinstance(item_data, dict):
        raw_str = json.dumps(item_data, ensure_ascii=False)
        if 'text' in item_data and len(item_data) == 1:
            extracted = extract_key_values(item_data.get('text', ''))
        else:
            extracted = item_data
    else:
        return None

    return PendingNotice(
        channel=channel_name or 'aibao',
        raw_data=raw_str,
        status='pending',
        created_at=datetime.utcnow(),
        **extracted_notice_values(extracted)
    )


def pending_to_payload(pending):
    """待审记录 -> camelCase 请求体，便于复用 notice_field_updates。"""
    return {
        'phone': pending.phone,
        'name': pending.name,
        'nickname': pending.nickname,
        'gender': pending.gender,
        'age': pending.age,
        'socialAccount': pending.social_account,
        'occupation': pending.occupation,
        'income': pending.income,
        'education': pending.education,
        'isPublicSector': pending.is_public_sector,
        'height': pending.height,
        'weight': pending.weight,
        'publisherRole': pending.publisher_role,
        'workCity': pending.work_city,
        'housingLocation': pending.housing_location,
        'images': normalize_images(pending.images),
        'remark': pending.remark,
    }


def notice_values_from_pending(pending, *, income_parser=parse_strict_income):
    """待审记录（可叠加管理员修正）-> Notice 字段字典。"""
    return notice_field_updates(pending_to_payload(pending), income_parser=income_parser)


__all__ = [
    'MAX_IMAGES',
    'age_from_birthday',
    'apply_notice_field_updates',
    'attach_publisher_verification',
    'extracted_notice_values',
    'images_to_json',
    'notice_field_updates',
    'notice_values_from_pending',
    'normalize_images',
    'parse_strict_income',
    'pending_from_item',
    'pending_to_payload',
    'to_bool',
    'to_int',
]
