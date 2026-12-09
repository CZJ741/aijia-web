# backend/routes/admin/pending.py
"""第三方渠道同步数据预审与批量入库。"""
from datetime import datetime

from flask import jsonify, request
from sqlalchemy import or_

from models import Notice, PendingNotice, db
from services.income_service import IncomeValueError
from services.notice_fields import (
    notice_field_updates,
    notice_values_from_pending,
    pending_to_payload,
)
from utils.admin_auth import admin_required
from utils.pagination import paginate

from . import admin_bp


@admin_bp.route('/pending-notices', methods=['GET'])
@admin_required
def admin_get_pending_notices():
    """获取待审启事列表（分页、渠道、状态、关键词筛选）"""
    status = request.args.get('status', 'pending')
    channel = request.args.get('channel', '')
    keyword = (request.args.get('keyword') or '').strip()

    query = PendingNotice.query
    if status and status != 'all':
        query = query.filter(PendingNotice.status == status)
    if channel:
        query = query.filter(PendingNotice.channel == channel)
    if keyword:
        query = query.filter(or_(
            PendingNotice.name.like(f'%{keyword}%'),
            PendingNotice.phone.like(f'%{keyword}%'),
            PendingNotice.occupation.like(f'%{keyword}%'),
            PendingNotice.remark.like(f'%{keyword}%')
        ))

    items, meta = paginate(
        query.order_by(PendingNotice.created_at.desc()),
        default_size=10,
        max_size=100
    )
    return jsonify(code=0, data={**meta, 'list': [item.to_dict() for item in items]})


@admin_bp.route('/pending-notices/<int:pending_id>', methods=['GET'])
@admin_required
def admin_get_pending_notice_detail(pending_id):
    """获取单条待审启事详情"""
    pending = PendingNotice.query.get(pending_id)
    if not pending:
        return jsonify(code=404, msg='待审启事不存在'), 404
    return jsonify(code=0, data=pending.to_dict())


@admin_bp.route('/pending-notices/batch-approve', methods=['POST'])
@admin_required
def admin_batch_approve_pending():
    """批量审核通过并入库，请求参数 ids: [1, 2, 3]"""
    data = request.get_json() or {}
    ids = data.get('ids', [])
    if not isinstance(ids, list) or not ids:
        return jsonify(code=400, msg='请选择要入库的记录'), 400

    pendings = PendingNotice.query.filter(
        PendingNotice.id.in_(ids),
        PendingNotice.status == 'pending'
    ).all()

    if not pendings:
        return jsonify(code=400, msg='未找到符合待审状态的记录'), 400

    approved_count = 0
    now = datetime.utcnow()

    for pending in pendings:
        notice = Notice(
            user_id=0,
            source=pending.channel or 'aibao',
            created_at=now,
            updated_at=now,
            **notice_values_from_pending(pending)
        )
        db.session.add(notice)
        db.session.flush()

        pending.status = 'approved'
        pending.notice_id = notice.id
        pending.reviewed_at = now
        approved_count += 1

    db.session.commit()
    return jsonify(code=0, msg=f'成功批量入库 {approved_count} 条启事', data={'approvedCount': approved_count})


@admin_bp.route('/pending-notices/<int:pending_id>/approve', methods=['POST'])
@admin_required
def admin_single_approve_pending(pending_id):
    """单条审核通过并入库（支持在入库前修改字段）"""
    pending = PendingNotice.query.get(pending_id)
    if not pending:
        return jsonify(code=404, msg='记录不存在'), 404
    if pending.status == 'approved':
        return jsonify(code=400, msg='该记录已审核入库，请勿重复操作'), 400

    data = request.get_json() or {}
    # 管理员修正字段覆盖待审记录原值
    payload = {**pending_to_payload(pending), **data}
    try:
        values = notice_field_updates(payload)
    except IncomeValueError as e:
        return jsonify(code=400, msg=str(e)), 400

    now = datetime.utcnow()
    notice = Notice(
        user_id=0,
        source=pending.channel or 'aibao',
        created_at=now,
        updated_at=now,
        **values
    )
    db.session.add(notice)
    db.session.flush()

    for attr, value in values.items():
        setattr(pending, attr, value)

    pending.status = 'approved'
    pending.notice_id = notice.id
    pending.reviewed_at = now
    db.session.commit()

    return jsonify(code=0, msg='审核入库成功', data={'noticeId': notice.id})


@admin_bp.route('/pending-notices/batch-reject', methods=['POST'])
@admin_required
def admin_batch_reject_pending():
    """批量拒绝/废弃记录，请求参数 ids: [...], reason: '拒绝理由'（可选）"""
    data = request.get_json() or {}
    ids = data.get('ids', [])
    reason = str(data.get('reason') or '管理员审核未通过').strip()

    if not isinstance(ids, list) or not ids:
        return jsonify(code=400, msg='请选择要拒绝的记录'), 400

    pendings = PendingNotice.query.filter(
        PendingNotice.id.in_(ids),
        PendingNotice.status == 'pending'
    ).all()

    if not pendings:
        return jsonify(code=400, msg='未找到符合待审状态的记录'), 400

    now = datetime.utcnow()
    for pending in pendings:
        pending.status = 'rejected'
        pending.reject_reason = reason
        pending.reviewed_at = now

    db.session.commit()
    return jsonify(code=0, msg=f'已将选中的 {len(pendings)} 条记录标记为拒绝')
