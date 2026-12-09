# backend/routes/admin/users.py
"""用户与会员管理。"""
from datetime import datetime

from flask import jsonify, request
from sqlalchemy import func, or_

from config import Config
from models import Notice, User, db
from utils.admin_auth import admin_required
from utils.pagination import paginate
from utils.password import hash_password

from . import admin_bp


@admin_bp.route('/users', methods=['GET'])
@admin_required
def admin_get_users():
    """用户列表分页与搜索"""
    keyword = (request.args.get('keyword') or '').strip()
    membership_type = request.args.get('membershipType')

    query = User.query

    if keyword:
        query = query.filter(or_(
            User.phone.ilike(f'%{keyword}%'),
            User.name.ilike(f'%{keyword}%')
        ))

    if membership_type:
        query = query.filter(User.membership_type == membership_type)

    users, meta = paginate(query.order_by(User.id.desc()), default_size=10)

    # 一次性统计发布数，避免逐用户查询
    user_ids = [u.id for u in users]
    published_counts = {}
    if user_ids:
        published_counts = dict(
            db.session.query(Notice.user_id, func.count(Notice.id))
            .filter(Notice.user_id.in_(user_ids))
            .group_by(Notice.user_id)
            .all()
        )

    res_list = []
    for u in users:
        d = u.to_dict()
        d['publishedCount'] = published_counts.get(u.id, 0)
        d['monthlyNoticeCount'] = u.monthly_notice_count or 0
        d['dailyNoticeCount'] = u.daily_notice_count or 0
        res_list.append(d)

    return jsonify(code=0, data={**meta, 'list': res_list})


@admin_bp.route('/users/<int:user_id>/membership', methods=['PUT'])
@admin_required
def admin_update_user_membership(user_id):
    """管理员手动修改用户会员等级与到期时间"""
    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg='用户不存在'), 404

    data = request.get_json() or {}
    membership_type = data.get('membershipType')
    expire_str = data.get('membershipExpire')  # 形如 '2027-01-01' 或 '2027-01-01 00:00:00'

    if membership_type not in ('free', 'member', 'vip'):
        return jsonify(code=400, msg='无效的会员类型，支持 free / member / vip'), 400

    user.membership_type = membership_type
    if expire_str:
        try:
            if 'T' in expire_str:
                expire_str = expire_str.replace('T', ' ').split('.')[0]
            if len(expire_str) == 10:
                user.membership_expire = datetime.strptime(expire_str, '%Y-%m-%d')
            else:
                user.membership_expire = datetime.strptime(expire_str[:19], '%Y-%m-%d %H:%M:%S')
        except Exception as e:
            return jsonify(code=400, msg=f'到期时间格式错误: {str(e)}'), 400
    elif membership_type == 'free':
        user.membership_expire = None

    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='会员状态已更新', data=user.to_dict())


@admin_bp.route('/users/<int:user_id>/quota', methods=['PUT'])
@admin_required
def admin_update_user_quota(user_id):
    """管理员重置/调整用户配额"""
    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg='用户不存在'), 404

    data = request.get_json() or {}
    if 'monthlyNoticeCount' in data:
        user.monthly_notice_count = max(0, int(data.get('monthlyNoticeCount') or 0))
    if 'dailyNoticeCount' in data:
        user.daily_notice_count = max(0, int(data.get('dailyNoticeCount') or 0))

    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='配额已调整', data={
        'monthlyNoticeCount': user.monthly_notice_count,
        'dailyNoticeCount': user.daily_notice_count
    })


@admin_bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@admin_required
def admin_reset_user_password(user_id):
    """管理员重置用户密码：恢复为系统默认密码，并强制该账号已登录的会话下线。"""
    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg='用户不存在'), 404

    user.password_hash = hash_password(Config.DEFAULT_USER_PASSWORD)
    user.token_version = (user.token_version or 1) + 1
    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='密码已重置为默认密码，该用户需重新登录')


@admin_bp.route('/users/<int:user_id>/verification', methods=['DELETE'])
@admin_required
def admin_reset_user_verification(user_id):
    """管理员撤销用户实名认证（含真实姓名、脱敏证件号、证件哈希一并抹除）

    抹除 id_card_no_hash 后，该身份证即被释放，可被本人或其他账号重新认证。
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg='用户不存在'), 404
    if not user.is_verified:
        return jsonify(code=400, msg='该用户当前未实名，无需撤销'), 400

    # 昵称若由实名认证自动带入（与真实姓名一致），同步还原为手机号
    if user.id_card_name and user.name == user.id_card_name:
        user.name = user.phone

    user.is_verified = 0
    user.id_card_name = ''
    user.id_card_no_masked = ''
    user.id_card_no_hash = ''
    user.verified_at = None
    user.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='实名信息已撤销并清除', data=user.to_dict())
