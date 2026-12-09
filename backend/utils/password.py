# backend/utils/password.py
"""用户密码哈希与校验 — 只负责加解密，不依赖数据库或请求上下文。"""
from hmac import compare_digest

from werkzeug.security import check_password_hash, generate_password_hash

# 密码长度约束：下限对齐默认密码 11111（5 位），上限防止超长输入拖慢哈希计算
MIN_PASSWORD_LENGTH = 5
MAX_PASSWORD_LENGTH = 32


def is_valid_password_format(raw: str) -> bool:
    """密码格式校验：仅限长度，不强制复杂度。"""
    length = len(str(raw or ''))
    return MIN_PASSWORD_LENGTH <= length <= MAX_PASSWORD_LENGTH


def hash_password(raw: str) -> str:
    """生成密码哈希（werkzeug 默认 scrypt，自带随机盐）。"""
    return generate_password_hash(str(raw or ''))


def verify_password(password_hash: str, raw: str) -> bool:
    """校验明文密码是否与哈希匹配；空哈希一律不通过。"""
    if not password_hash:
        return False
    return check_password_hash(password_hash, str(raw or ''))


def matches_default(raw: str, default: str) -> bool:
    """常量时间比较默认密码，供历史账号首次登录时初始化密码。"""
    return compare_digest(str(raw or ''), str(default or ''))
