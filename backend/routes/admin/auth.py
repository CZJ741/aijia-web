# backend/routes/admin/auth.py
"""管理员认证。"""
from flask import g, jsonify, request

from config import Config
from utils.admin_auth import admin_required, generate_admin_token

from . import admin_bp


@admin_bp.route('/login', methods=['POST'])
def admin_login():
    """管理员登录接口"""
    data = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if not username or not password:
        return jsonify(code=400, msg='请输入用户名和密码'), 400

    if username != Config.ADMIN_USERNAME or password != Config.ADMIN_PASSWORD:
        return jsonify(code=401, msg='用户名或密码错误'), 401

    token = generate_admin_token(username)
    return jsonify(code=0, msg='登录成功', data={
        'token': token,
        'user': {
            'username': username,
            'role': 'super_admin',
            'name': '系统超级管理员'
        }
    })


@admin_bp.route('/info', methods=['GET'])
@admin_required
def admin_info():
    """获取当前登录管理员信息"""
    return jsonify(code=0, data={
        'username': g.admin_username,
        'role': 'super_admin',
        'name': '系统超级管理员',
        'roles': ['admin']
    })


@admin_bp.route('/logout', methods=['POST'])
@admin_required
def admin_logout():
    """退出登录"""
    return jsonify(code=0, msg='已成功退出登录')
