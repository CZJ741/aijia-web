# backend/utils/validators.py
"""通用输入校验。"""
import re

_PHONE_RE = re.compile(r'^1[3-9]\d{9}$')


def is_valid_phone(phone):
    """中国大陆 11 位手机号。"""
    return bool(phone) and bool(_PHONE_RE.match(str(phone).strip()))
