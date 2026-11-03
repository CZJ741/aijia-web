# backend/routes/user.py
"""用户信息"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from models import db, User, Notice, NoticeView, MembershipOrder, UserBlock, NoticeWish
from services.quota_service import get_membership_limit, get_quota_info
from utils.sms_service import sms_service
from utils.file_cleaner import delete_notice_images
from utils.wechat_security import WeChatSecurity

user_bp = Blueprint('user', __name__)


@user_bp.route('/profile', methods=['POST'])
def update_profile():
    user_id = request.headers.get('X-User-Id', '')
    if not user_id.isdigit():
        return jsonify(code=401, msg='请先登录'), 401
    user = db.session.get(User, int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    data = request.get_json(silent=True) or {}
    name = data.get('name')
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 20:
        return jsonify(code=400, msg='用户名称需为1至20个字符'), 400
    is_safe, error = WeChatSecurity.check_text(name.strip(), openid=user.openid)
    if not is_safe:
        return jsonify(code=400, msg=error or '用户名称包含违规内容'), 400

    user.name = name.strip()
    user.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(code=0, msg='名称已修改', data={'user': user.to_dict()})


@user_bp.route('/profile', methods=['GET'])
def get_profile():
    """获取用户信息及配额"""
    user_id = request.args.get('userId') or request.headers.get('X-User-Id')
    phone = request.args.get('phone')

    user = None
    if user_id:
        user = User.query.get(int(user_id))
    elif phone:
        user = User.query.filter_by(phone=phone).first()

    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    # 启事数量（按user_id或手机号匹配）
    notice_count = Notice.query.filter(
        (Notice.user_id == user.id) | (Notice.phone == user.phone)
    ).count()

    # 当前周期已分配启事数
    period_type, period_limit = get_membership_limit(user)
    db.session.commit()
    now = datetime.utcnow()
    if period_type == 'daily':
        period_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    assigned_count = NoticeView.query.filter(
        NoticeView.user_id == user.id,
        NoticeView.viewed_at >= period_start
    ).count()
    quota = get_quota_info(user, assigned_count)

    user_dict = user.to_dict()
    user_dict['noticeCount'] = notice_count

    return jsonify(code=0, data={
        'user': user_dict,
        'quota': quota
    })


@user_bp.route('/notices', methods=['GET'])
def get_my_notices():
    """获取我的启事列表（按user_id或手机号匹配）"""

    user_id = request.args.get('userId') or request.headers.get('X-User-Id')

    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    notices = Notice.query.filter(
        (Notice.user_id == int(user_id)) | (Notice.phone == user.phone)
    ).order_by(Notice.created_at.desc()).all()

    # 携带发布人实名状态（当前用户如果已实名，名下启事即为已实名）
    is_user_verified = bool(user.is_verified)

    return jsonify(code=0, data={
        'notices': [n.to_dict(is_publisher_verified=is_user_verified) for n in notices]
    })


@user_bp.route('/wishes', methods=['GET'])
def get_my_wishes():
    """获取当前登录用户的意愿/心动启事列表"""
    user_id = request.args.get('userId') or request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    # 查询该用户的意愿记录，按加入时间倒序
    wishes = NoticeWish.query.filter_by(user_id=user.id).order_by(NoticeWish.created_at.desc()).all()
    wish_notice_ids = [w.notice_id for w in wishes]

    if not wish_notice_ids:
        return jsonify(code=0, data={'notices': [], 'wishIds': []})

    # 查询启事详情并按意愿添加顺序保持
    notices = Notice.query.filter(Notice.id.in_(wish_notice_ids)).all()
    notice_map = {n.id: n for n in notices}

    result = []
    for wid in wish_notice_ids:
        if wid in notice_map:
            n_dict = notice_map[wid].to_dict()
            # 标记为已加入意愿
            n_dict['isWished'] = True
            result.append(n_dict)

    return jsonify(code=0, data={
        'notices': result,
        'wishIds': wish_notice_ids
    })


@user_bp.route('/wish/toggle', methods=['POST'])
def toggle_wish():
    """加入/取消加入意愿列表"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    data = request.get_json() or {}
    notice_id = data.get('noticeId')
    if not notice_id:
        return jsonify(code=400, msg='缺少启事 ID'), 400

    notice = Notice.query.get(int(notice_id))
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    # 查重
    existing = NoticeWish.query.filter_by(user_id=user.id, notice_id=notice.id).first()
    if existing:
        # 取消收藏
        db.session.delete(existing)
        db.session.commit()
        return jsonify(code=0, msg='已移出我的意愿', data={'isWished': False, 'noticeId': notice.id})
    else:
        # 添加收藏
        wish = NoticeWish(user_id=user.id, notice_id=notice.id, created_at=datetime.utcnow())
        db.session.add(wish)
        db.session.commit()
        return jsonify(code=0, msg='已加入我的意愿', data={'isWished': True, 'noticeId': notice.id})


@user_bp.route('/wish/ids', methods=['GET'])
def get_my_wish_ids():
    """快速获取当前用户已收藏的启事 ID 列表（用于批量点亮红心）"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=0, data={'wishIds': []})

    wishes = NoticeWish.query.filter_by(user_id=int(user_id)).all()
    return jsonify(code=0, data={'wishIds': [w.notice_id for w in wishes]})



@user_bp.route('/deleteAccount', methods=['POST'])
def delete_account():
    """注销账号：短信验证码校验后，删除用户及其全部关联数据与上传图片（启事、查看记录、会员订单）"""
    user_id = request.args.get('userId') or request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    # 1. 强安全校验：必须验证短信验证码，防误操作或他人盗用
    data = request.get_json(silent=True) or {}
    code = str(data.get('code') or '').strip()
    if not code:
        return jsonify(code=400, msg='请输入短信验证码'), 400

    if not sms_service.verify_code(user.phone, code):
        return jsonify(code=400, msg='验证码错误或已过期'), 400

    try:
        # 2. 查找该用户的启事（含系统导入但手机号属于该用户的启事）
        own_notices = Notice.query.filter(
            (Notice.user_id == user.id) | (Notice.phone == user.phone)
        ).all()
        own_notice_ids = [n.id for n in own_notices]

        # 3. 清理启事上传在服务器本地的物理图片文件
        for n in own_notices:
            if n.images:
                delete_notice_images(n.images)

        # 4. 删除这些启事被其他用户查看的记录（避免外键残留）
        if own_notice_ids:
            NoticeView.query.filter(NoticeView.notice_id.in_(own_notice_ids)).delete(synchronize_session=False)

        # 5. 删除启事本身
        for n in own_notices:
            db.session.delete(n)

        # 6. 删除该用户的查看记录
        NoticeView.query.filter(NoticeView.user_id == user.id).delete(synchronize_session=False)

        # 7. 删除该用户的会员订单与意愿记录
        MembershipOrder.query.filter(MembershipOrder.user_id == user.id).delete(synchronize_session=False)
        NoticeWish.query.filter(NoticeWish.user_id == user.id).delete(synchronize_session=False)
        if own_notice_ids:
            NoticeWish.query.filter(NoticeWish.notice_id.in_(own_notice_ids)).delete(synchronize_session=False)

        # 8. 删除用户
        deleted_user_id = user.id
        db.session.delete(user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, msg=f'注销失败: {str(e)}'), 500

    return jsonify(code=0, msg='注销成功，您的个人信息及关联启事已全部删除', data={
        'deletedUserId': str(deleted_user_id)
    })


@user_bp.route('/block', methods=['POST'])
def block_user():
    """UGC 用户拉黑/屏蔽接口（审核合规刚需）"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录后再操作'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    data = request.get_json() or {}
    target_user_id = data.get('targetUserId')
    notice_id = data.get('noticeId')

    # 若未直接传 targetUserId，尝试从 noticeId 获取
    if not target_user_id and notice_id:
        notice = Notice.query.get(int(notice_id))
        if notice:
            target_user_id = notice.user_id

    if not target_user_id:
        return jsonify(code=400, msg='请指定要屏蔽的目标用户'), 400

    target_user_id = int(target_user_id)
    if target_user_id == user.id:
        return jsonify(code=400, msg='不能屏蔽自己'), 400

    # 查重后入库
    existing = UserBlock.query.filter_by(user_id=user.id, blocked_user_id=target_user_id).first()
    if not existing:
        block = UserBlock(user_id=user.id, blocked_user_id=target_user_id)
        db.session.add(block)
        db.session.commit()

    return jsonify(code=0, msg='已屏蔽该用户，平台将不再为您推荐其发布的相亲启事')


@user_bp.route('/verify', methods=['POST'])
def submit_verification():
    """实名认证提交接口"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    if user.is_verified:
        return jsonify(code=400, msg='您已完成实名认证，无需重复认证'), 400

    data = request.get_json() or {}
    real_name = (data.get('realName') or '').strip()
    id_card_no = (data.get('idCardNo') or '').strip().upper()

    if not real_name:
        return jsonify(code=400, msg='请输入真实姓名'), 400
    if not id_card_no:
        return jsonify(code=400, msg='请输入身份证号码'), 400

    from services.verification import verification_service

    # 计算哈希查重，防止一证被多个账号冒用
    id_hash = verification_service.hash_id_card(id_card_no)
    existing_user = User.query.filter(User.id_card_no_hash == id_hash, User.id != user.id).first()
    if existing_user:
        return jsonify(code=400, msg='该身份证已被其他账号认证，请勿重复使用'), 400

    # 执行核验 (DIP 抽象调用)
    success, msg = verification_service.verify(real_name, id_card_no)
    if not success:
        return jsonify(code=400, msg=msg or '身份证与姓名核验不一致'), 400

    # 核验通过，更新用户认证信息并脱敏保存
    user.is_verified = 1
    user.id_card_name = real_name
    user.id_card_no_masked = verification_service.mask_id_card(id_card_no)
    user.id_card_no_hash = id_hash
    user.verified_at = datetime.now()

    # 如果用户名字为空或为手机号，可自动设为脱敏姓名或真实姓名
    if not user.name or user.name == user.phone:
        user.name = real_name

    db.session.commit()

    return jsonify(code=0, msg='实名认证成功', data={
        'user': user.to_dict()
    })


@user_bp.route('/verify/status', methods=['GET'])
def get_verification_status():
    """获取实名认证状态"""
    user_id = request.headers.get('X-User-Id')
    if not user_id:
        return jsonify(code=401, msg='请先登录'), 401

    user = User.query.get(int(user_id))
    if not user:
        return jsonify(code=401, msg='用户不存在'), 401

    return jsonify(code=0, data={
        'isVerified': bool(user.is_verified),
        'idCardNameMasked': user.to_dict().get('idCardNameMasked', ''),
        'idCardNoMasked': user.id_card_no_masked or '',
        'verifiedAt': user.verified_at.isoformat() if user.verified_at else None
    })


