# backend/routes/admin/common.py
"""管理端公共鉴权。"""
from functools import wraps

from flask import jsonify, request

from config import Config
from utils.admin_auth import verify_admin_token


def admin_or_init_pwd_required(view):
    """允许管理员 Token（Authorization）或初始化密码（X-Init-Password）访问。"""
    @wraps(view)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        token = auth_header[7:].strip() if auth_header.startswith('Bearer ') else ''
        init_pwd = request.headers.get('X-Init-Password', '')

        valid_token = bool(verify_admin_token(token))
        valid_pwd = bool(Config.ADMIN_PASSWORD) and init_pwd == Config.ADMIN_PASSWORD
        if not valid_token and not valid_pwd:
            return jsonify(code=401, msg='未授权访问'), 401
        return view(*args, **kwargs)
    return wrapper
