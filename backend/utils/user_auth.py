# backend/utils/user_auth.py
"""用户端登录 Token：签发、校验、鉴权装饰器。

沿用管理端的 HMAC-SHA256 方案，不引入第三方依赖。
Token 载荷：{uid, ver, iat, exp}
- uid: 用户 ID
- ver: 令牌版本号，与 users.token_version 比对，用于退出登录 / 强制下线
- exp: 过期时间戳
"""
import base64
import hashlib
import hmac
import json
import time
from functools import wraps

from flask import current_app, g, has_app_context, jsonify, request

from config import Config
from models import User, db


def _config_value(key, default=None):
    """优先读 Flask 应用配置（便于测试注入），回退到全局 Config。"""
    if has_app_context():
        value = current_app.config.get(key)
        if value not in (None, ''):
            return value
    return getattr(Config, key, default)


def token_secret():
    return _config_value('USER_TOKEN_SECRET', '') or ''


def token_expire_seconds():
    return int(_config_value('USER_TOKEN_EXPIRE_SECONDS', 30 * 86400))


def legacy_header_enabled():
    """是否仍兼容旧客户端的 X-User-Id / userId 传参。"""
    return bool(_config_value('USER_TOKEN_LEGACY_HEADER_ENABLED', True))


def _b64encode(raw):
    return base64.urlsafe_b64encode(raw).decode('utf-8').rstrip('=')


def _b64decode(text):
    pad = len(text) % 4
    if pad:
        text += '=' * (4 - pad)
    return base64.urlsafe_b64decode(text)


def _sign(payload_b64, secret):
    digest = hmac.new(secret.encode('utf-8'), payload_b64.encode('utf-8'), hashlib.sha256).digest()
    return _b64encode(digest)


def generate_user_token(user, expires_in=None):
    """为指定用户签发登录 Token。密钥缺失时抛 RuntimeError，由路由返回 503。"""
    secret = token_secret()
    if not secret:
        raise RuntimeError('未配置 USER_TOKEN_SECRET，无法签发用户 Token')

    now = int(time.time())
    payload = {
        'uid': int(user.id),
        'ver': int(user.token_version or 1),
        'iat': now,
        'exp': now + int(token_expire_seconds() if expires_in is None else expires_in),
    }
    payload_b64 = _b64encode(json.dumps(payload, separators=(',', ':')).encode('utf-8'))
    return f"{payload_b64}.{_sign(payload_b64, secret)}"


def verify_user_token(token):
    """校验签名与有效期，成功返回载荷字典，失败返回 None。"""
    secret = token_secret()
    if not token or '.' not in token or not secret:
        return None

    try:
        payload_b64, signature_b64 = token.split('.', 1)
        if not hmac.compare_digest(signature_b64, _sign(payload_b64, secret)):
            return None

        payload = json.loads(_b64decode(payload_b64).decode('utf-8'))
        if int(payload.get('exp', 0)) < time.time():
            return None
        if not isinstance(payload.get('uid'), int):
            return None
        return payload
    except Exception:
        return None


def extract_token():
    """从 Authorization: Bearer <token> 取 Token。"""
    header = (request.headers.get('Authorization') or '').strip()
    if header.lower().startswith('bearer '):
        return header[7:].strip()
    return ''


def resolve_user_from_token(token):
    """Token -> 用户对象；签名、有效期、版本号任一不匹配都返回 None。"""
    payload = verify_user_token(token)
    if not payload:
        return None

    user = db.session.get(User, payload['uid'])
    if user is None:
        return None
    if int(user.token_version or 1) != int(payload.get('ver', 0)):
        return None
    return user


def user_required(message='请先登录'):
    """强校验装饰器：只认 Token，不做旧请求头兼容。"""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = resolve_user_from_token(extract_token())
            if user is None:
                return jsonify(code=401, msg=message), 401
            g.user = user
            g.user_id = user.id
            return view(*args, **kwargs)
        return wrapper
    return decorator
