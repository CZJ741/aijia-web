# backend/routes/admin/__init__.py
"""管理后台 API 包：按业务域拆分，统一挂在 admin_bp 上。"""
from flask import Blueprint

admin_bp = Blueprint('admin', __name__)

from . import auth, dashboard, notices, users, orders, reports, pending, importer  # noqa: E402,F401
