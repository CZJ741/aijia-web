# backend/routes/admin/orders.py
"""订单与对账管理。"""
from datetime import datetime, timedelta

from flask import jsonify, request
from sqlalchemy import or_

from models import MembershipOrder, User, db
from utils.admin_auth import admin_required
from utils.money import cents_to_yuan
from utils.pagination import paginate

from . import admin_bp


@admin_bp.route('/orders', methods=['GET'])
@admin_required
def admin_get_orders():
    """订单列表分页与搜索"""
    keyword = (request.args.get('keyword') or '').strip()
    status = request.args.get('status')
    order_type = request.args.get('type')

    query = MembershipOrder.query

    if keyword:
        # 支持按订单号或微信单号搜索
        query = query.filter(or_(
            MembershipOrder.order_no.ilike(f'%{keyword}%'),
            MembershipOrder.transaction_id.ilike(f'%{keyword}%')
        ))

    if status:
        query = query.filter(MembershipOrder.status == status)
    if order_type:
        query = query.filter(MembershipOrder.type == order_type)

    orders, meta = paginate(query.order_by(MembershipOrder.id.desc()), default_size=10)

    # 一次性取出本页用户，避免逐单查询
    user_ids = {o.user_id for o in orders if o.user_id}
    users = {}
    if user_ids:
        users = {u.id: u for u in User.query.filter(User.id.in_(user_ids)).all()}

    res_list = []
    for o in orders:
        user = users.get(o.user_id)
        d = o.to_dict()
        d['userPhone'] = user.phone if user else '未知用户'
        d['userName'] = user.name if user else '未实名'
        d['amountYuan'] = cents_to_yuan(o.amount)
        res_list.append(d)

    return jsonify(code=0, data={**meta, 'list': res_list})


@admin_bp.route('/orders/<int:order_id>/fulfill', methods=['POST'])
@admin_required
def admin_manual_fulfill_order(order_id):
    """管理员手动补单：将未支付或异常订单核销为 paid，并为对应用户自动开通权益"""
    order = MembershipOrder.query.get(order_id)
    if not order:
        return jsonify(code=404, msg='订单不存在'), 404

    user = User.query.get(order.user_id)
    if not user:
        return jsonify(code=404, msg='关联用户不存在'), 404

    order.status = 'paid'
    order.paid_at = datetime.utcnow()

    # 开通会员：若已是会员则在原有基础上顺延1年，否则从当前时间起算1年
    now = datetime.utcnow()
    current_expire = user.membership_expire
    base_time = current_expire if current_expire and current_expire > now else now
    user.membership_type = order.type
    user.membership_expire = base_time + timedelta(days=365)
    user.updated_at = now

    db.session.commit()

    return jsonify(code=0, msg='手动补单核销成功，已为用户激活会员权益', data=order.to_dict())
