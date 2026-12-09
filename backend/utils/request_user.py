# backend/utils/request_user.py
"""请求身份解析：优先校验用户端 Token，兼容期回退旧请求头。

- 请求带 Authorization: Bearer <token> 时只认 Token（Token 无效即未登录，
  不会再回退 X-User-Id，避免用旧头绕过校验）。
- 不带 Token 时，若 USER_TOKEN_LEGACY_HEADER_ENABLED 为 true，兼容
  X-User-Id 请求头与 ?userId= 参数，供尚未升级的旧客户端过渡。
"""
from functools import wraps

from flask import g, jsonify, request

from models import User, db
from utils.user_auth import extract_token, legacy_header_enabled, resolve_user_from_token


def _legacy_enabled():
    return legacy_header_enabled()


def _legacy_user_id(*, prefer_query=False):
    raw = request.args.get('userId') if prefer_query else None
    if not raw:
        raw = request.headers.get('X-User-Id')
    raw = str(raw or '').strip()
    if not raw.isdigit():
        return None
    return int(raw)


def get_request_user(*, prefer_query=False):
    """取当前用户对象，未登录/Token 无效/用户不存在时返回 None。"""
    token = extract_token()
    if token:
        return resolve_user_from_token(token)

    if not _legacy_enabled():
        return None

    user_id = _legacy_user_id(prefer_query=prefer_query)
    if user_id is None:
        return None
    return db.session.get(User, user_id)


def get_user_id(*, prefer_query=False):
    """取当前用户 ID（兼容旧调用点）。"""
    user = get_request_user(prefer_query=prefer_query)
    return user.id if user else None


def login_required(*, prefer_query=False, message='请先登录', missing_message='用户不存在'):
    """登录校验装饰器，成功后通过 g.user 提供当前用户。"""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = get_request_user(prefer_query=prefer_query)
            if user is None:
                if extract_token() or _legacy_user_id(prefer_query=prefer_query) is not None:
                    return jsonify(code=401, msg=missing_message), 401
                return jsonify(code=401, msg=message), 401
            g.user = user
            g.user_id = user.id
            return view(*args, **kwargs)
        return wrapper
    return decorator
