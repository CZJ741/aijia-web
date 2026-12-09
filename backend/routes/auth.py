# backend/routes/auth.py
"""登录认证 — 短信验证码登录 + 用户端 Token"""
from datetime import datetime

from flask import Blueprint, g, jsonify, request

from config import Config
from models import Notice, User, db
from utils.password import (
    hash_password,
    is_valid_password_format,
    matches_default,
    verify_password,
)
from utils.request_user import get_request_user
from utils.sms_service import sms_service
from utils.user_auth import generate_user_token, legacy_header_enabled, user_required
from utils.validators import is_valid_phone
from utils.wechat_pay import wechat_pay

auth_bp = Blueprint('auth', __name__)


def _issue_login(user, *, is_new_user=False, msg='登录成功'):
    """统一登录响应：返回用户资料与 Token；密钥缺失时拒绝签发。"""
    try:
        token = generate_user_token(user)
    except RuntimeError:
        return jsonify(code=503, msg='服务端未配置登录令牌密钥，请联系管理员'), 503

    return jsonify(code=0, msg=msg, data={
        'user': user.to_dict(),
        'token': token,
        'expiresIn': Config.USER_TOKEN_EXPIRE_SECONDS,
        'isNewUser': is_new_user,
    })


def _create_user_from_notice(phone, notice=None, openid=''):
    """创建用户档案；若该手机号已有启事，则用启事里的基础信息初始化。"""
    user = User(
        phone=phone,
        openid=openid,
        name=phone,
        gender=notice.gender if notice else '',
        occupation=(notice.occupation or '') if notice else '',
        income=notice.income if notice else None,
        is_public_sector=notice.is_public_sector if notice else False,
        height=(notice.height or 0) if notice else 0,
        weight=(notice.weight or 0) if notice else 0,
        membership_type='free',
        password_hash=hash_password(Config.DEFAULT_USER_PASSWORD),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        last_login_at=datetime.utcnow(),
    )
    db.session.add(user)
    db.session.commit()
    return user


def _bind_openid(user, wx_code):
    """用 wx.login 的 code 换取 openid 并绑定；失败不阻断登录。"""
    if not wx_code:
        return
    try:
        session_info = wechat_pay.code2session(wx_code)
        openid = session_info.get('openid')
        if openid:
            user.openid = openid
    except Exception:
        pass


@auth_bp.route('/login', methods=['POST'])
def login():
    """旧版「手机号直登」— 仅在兼容期内可用。

    该接口不校验任何凭证，任何人输入手机号即可获得身份，是账号被冒用的根源。
    兼容期内仅为尚未升级的旧客户端保留；`USER_TOKEN_LEGACY_HEADER_ENABLED`
    关闭后返回 410，强制客户端升级。
    """
    if not legacy_header_enabled():
        return jsonify(code=410, msg='客户端版本过低，请升级后使用手机验证码登录'), 410

    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    wx_code = (data.get('code') or '').strip()

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400

    notice = Notice.query.filter_by(phone=phone).first()
    user = User.query.filter_by(phone=phone).first()

    if not notice and not user:
        return jsonify(code=404, msg='该手机号未预留档案，请切换至“注册”进行手机验证', data={
            'user': None,
            'isNewUser': True,
            'phone': phone
        })

    if not user:
        user = _create_user_from_notice(phone, notice)

    _bind_openid(user, wx_code)
    user.last_login_at = datetime.utcnow()
    db.session.commit()

    return _issue_login(user, is_new_user=False)


@auth_bp.route('/sms-login', methods=['POST'])
def sms_login():
    """手机号 + 短信验证码登录。账号不存在时，若该手机号已有启事则自动建档。"""
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    sms_code = (data.get('code') or '').strip()
    wx_code = (data.get('wxCode') or '').strip()

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400
    if not sms_code:
        return jsonify(code=400, msg='请输入验证码'), 400

    # 先判断账号是否存在，避免为未注册号码白白消耗验证码
    user = User.query.filter_by(phone=phone).first()
    notice = None
    if not user:
        notice = Notice.query.filter_by(phone=phone).first()
        if not notice:
            return jsonify(code=404, msg='该手机号还未注册，请先注册'), 404

    if not sms_service.verify_code(phone, sms_code):
        return jsonify(code=400, msg='验证码错误或已过期'), 400

    if not user:
        user = _create_user_from_notice(phone, notice)

    _bind_openid(user, wx_code)
    user.last_login_at = datetime.utcnow()
    db.session.commit()

    return _issue_login(user, is_new_user=False)


@auth_bp.route('/password-login', methods=['POST'])
def password_login():
    """手机号 + 密码登录（H5 端）。

    历史账号在引入密码前没有哈希，首次以默认密码登录时惰性写入，
    避免为存量用户单独跑迁移脚本。
    """
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    password = str(data.get('password') or '')

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400
    if not password:
        return jsonify(code=400, msg='请输入密码'), 400
    if not is_valid_password_format(password):
        return jsonify(code=401, msg='手机号或密码错误'), 401

    user = User.query.filter_by(phone=phone).first()
    if not user:
        return jsonify(code=404, msg='该手机号还未注册，请先注册'), 404

    if user.password_hash:
        if not verify_password(user.password_hash, password):
            return jsonify(code=401, msg='手机号或密码错误'), 401
    else:
        # 存量用户：只有默认密码能通过，通过后立即落库
        if not matches_default(password, Config.DEFAULT_USER_PASSWORD):
            return jsonify(code=401, msg='手机号或密码错误'), 401
        user.password_hash = hash_password(Config.DEFAULT_USER_PASSWORD)

    user.last_login_at = datetime.utcnow()
    db.session.commit()

    return _issue_login(user)


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """忘记密码：短信验证码校验通过后设置新密码，并令已签发 Token 全部失效。"""
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    sms_code = (data.get('code') or '').strip()
    password = str(data.get('password') or '')

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400
    if not sms_code:
        return jsonify(code=400, msg='请输入验证码'), 400
    if not is_valid_password_format(password):
        return jsonify(code=400, msg='密码长度需为 5～32 位'), 400

    user = User.query.filter_by(phone=phone).first()
    if not user:
        return jsonify(code=404, msg='该手机号还未注册，请先注册'), 404

    if not sms_service.verify_code(phone, sms_code):
        return jsonify(code=400, msg='验证码错误或已过期'), 400

    user.password_hash = hash_password(password)
    user.token_version = (user.token_version or 1) + 1
    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='密码已重置，请用新密码登录')


@auth_bp.route('/send-sms', methods=['POST'])
def send_sms():
    """
    发送手机验证码
    入参：{ "phone": "13800138000", "type": "register" | "login" | "reset_password" | "delete_account" }
    """
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    scene_type = (data.get('type') or 'register').strip()

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400

    existing_user = User.query.filter_by(phone=phone).first()

    # 场景策略校验
    if scene_type == 'register':
        if existing_user:
            return jsonify(code=400, msg='该手机号已注册，请直接登录'), 400
    elif scene_type == 'login':
        if not existing_user and not Notice.query.filter_by(phone=phone).first():
            return jsonify(code=404, msg='该手机号还未注册，请先注册'), 404
    elif scene_type == 'reset_password':
        if not existing_user:
            return jsonify(code=404, msg='该手机号还未注册，请先注册'), 404
    elif scene_type in ('delete_account', 'deregister'):
        if not existing_user:
            return jsonify(code=404, msg='用户不存在'), 404
        # 注销必须由本人登录后发起
        current = get_request_user()
        if current is None:
            return jsonify(code=401, msg='请先登录后再操作'), 401
        if current.id != existing_user.id:
            return jsonify(code=403, msg='手机号码与当前登录用户不一致'), 403

    success, msg = sms_service.send_code(phone)
    if not success:
        return jsonify(code=400, msg=msg or '发送失败'), 400

    return jsonify(code=0, msg=msg or '验证码已发送')


@auth_bp.route('/verify-register', methods=['POST'])
def verify_register():
    """新用户注册：验证码校验后建档并直接登录，返回 Token。"""
    data = request.get_json() or {}
    phone = (data.get('phone') or '').strip()
    sms_code = (data.get('code') or '').strip()
    wx_code = (data.get('wxCode') or '').strip()

    if not is_valid_phone(phone):
        return jsonify(code=400, msg='请输入正确的手机号码'), 400

    existing_user = User.query.filter_by(phone=phone).first()
    if existing_user:
        return jsonify(code=400, msg='该手机号已注册，请直接登录'), 400

    if not sms_code:
        return jsonify(code=400, msg='请输入验证码'), 400

    if not sms_service.verify_code(phone, sms_code):
        return jsonify(code=400, msg='验证码错误或已过期'), 400

    openid = ''
    if wx_code:
        try:
            session_info = wechat_pay.code2session(wx_code)
            openid = session_info.get('openid', '')
        except Exception:
            pass

    notice = Notice.query.filter_by(phone=phone).first()
    user = _create_user_from_notice(phone, notice, openid=openid)

    return _issue_login(user, is_new_user=True, msg='注册成功')


@auth_bp.route('/logout', methods=['POST'])
@user_required()
def logout():
    """退出登录：令牌版本号自增，令该账号已签发的所有 Token 立即失效。"""
    user = g.user
    user.token_version = (user.token_version or 1) + 1
    user.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(code=0, msg='已退出登录')


@auth_bp.route('/wx-login', methods=['POST'])
def wx_login():
    """用 wx.login 的 code 换取 openid。

    1. 请求带有效 Token 时，把 openid 绑定到当前登录用户；
    2. 否则按 openid 查找已绑定用户，实现静默恢复登录并签发 Token。
    不再接受客户端传入的 userId，避免把任意账号绑定到自己的微信。
    """
    data = request.get_json() or {}
    code = (data.get('code') or '').strip()

    if not code:
        return jsonify(code=400, msg='缺少微信登录凭证 code'), 400

    try:
        session_info = wechat_pay.code2session(code)
        openid = session_info.get('openid')
        if not openid:
            return jsonify(code=400, msg='获取 openid 失败'), 400

        user = get_request_user()
        if user:
            user.openid = openid
            db.session.commit()
        else:
            user = User.query.filter_by(openid=openid).first()
            if user:
                user.last_login_at = datetime.utcnow()
                db.session.commit()

        if not user:
            return jsonify(code=0, msg='成功获取 openid', data={
                'openid': openid,
                'user': None,
                'token': '',
            })

        token = generate_user_token(user)
        return jsonify(code=0, msg='成功获取 openid', data={
            'openid': openid,
            'user': user.to_dict(),
            'token': token,
            'expiresIn': Config.USER_TOKEN_EXPIRE_SECONDS,
        })
    except RuntimeError:
        return jsonify(code=503, msg='服务端未配置登录令牌密钥，请联系管理员'), 503
    except Exception as e:
        return jsonify(code=500, msg=str(e)), 500
