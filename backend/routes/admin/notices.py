# backend/routes/admin/notices.py
"""启事全生命周期管理。"""
from datetime import datetime

from flask import jsonify, request
from sqlalchemy import or_

from models import Notice, NoticeView, Report, db
from services.income_service import IncomeValueError
from services.notice_fields import apply_notice_field_updates, attach_publisher_verification
from utils.admin_auth import admin_required
from utils.pagination import paginate

from . import admin_bp


@admin_bp.route('/notices', methods=['GET'])
@admin_required
def admin_get_notices():
    """启事列表分页与多维筛选"""
    keyword = (request.args.get('keyword') or '').strip()
    gender = request.args.get('gender')
    source = request.args.get('source')
    housing_location = request.args.get('housingLocation')
    is_public_sector = request.args.get('isPublicSector')

    query = Notice.query

    if keyword:
        # 支持手机号、姓名、职业、昵称搜索
        query = query.filter(or_(
            Notice.name.ilike(f'%{keyword}%'),
            Notice.phone.ilike(f'%{keyword}%'),
            Notice.nickname.ilike(f'%{keyword}%'),
            Notice.occupation.ilike(f'%{keyword}%')
        ))

    if gender:
        query = query.filter(Notice.gender == gender)
    if source:
        query = query.filter(Notice.source == source)
    if housing_location:
        query = query.filter(Notice.housing_location == housing_location)
    if is_public_sector is not None and is_public_sector != '':
        query = query.filter(Notice.is_public_sector == (str(is_public_sector).lower() in ('true', '1')))

    items, meta = paginate(query.order_by(Notice.id.desc()), default_size=10)

    return jsonify(code=0, data={**meta, 'list': attach_publisher_verification(items)})


@admin_bp.route('/notices/<int:notice_id>', methods=['GET'])
@admin_required
def admin_get_notice_detail(notice_id):
    """获取单个启事完整未脱敏信息"""
    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404
    return jsonify(code=0, data=notice.to_dict())


@admin_bp.route('/notices/<int:notice_id>', methods=['PUT'])
@admin_required
def admin_update_notice(notice_id):
    """管理员修改启事资料"""
    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    data = request.get_json() or {}
    try:
        apply_notice_field_updates(notice, data)
    except IncomeValueError as e:
        return jsonify(code=400, msg=str(e)), 400

    notice.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(code=0, msg='更新成功', data=notice.to_dict())


@admin_bp.route('/notices/<int:notice_id>', methods=['DELETE'])
@admin_required
def admin_delete_notice(notice_id):
    """管理员删除启事"""
    notice = Notice.query.get(notice_id)
    if not notice:
        return jsonify(code=404, msg='启事不存在'), 404

    try:
        # 清理该启事相关的附属记录（查看记录、举报记录）
        NoticeView.query.filter_by(notice_id=notice.id).delete()
        Report.query.filter_by(notice_id=notice.id).delete()
        db.session.delete(notice)
        db.session.commit()
        return jsonify(code=0, msg='删除成功')
    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, msg=f'删除失败: {str(e)}'), 500


@admin_bp.route('/notices/batch-delete', methods=['POST'])
@admin_required
def admin_batch_delete_notices():
    """批量删除启事"""
    data = request.get_json() or {}
    ids = data.get('ids', [])
    if not ids or not isinstance(ids, list):
        return jsonify(code=400, msg='请提供要删除的启事ID列表'), 400

    try:
        NoticeView.query.filter(NoticeView.notice_id.in_(ids)).delete(synchronize_session=False)
        Report.query.filter(Report.notice_id.in_(ids)).delete(synchronize_session=False)
        Notice.query.filter(Notice.id.in_(ids)).delete(synchronize_session=False)
        db.session.commit()
        return jsonify(code=0, msg=f'成功批量删除 {len(ids)} 条启事')
    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, msg=f'批量删除失败: {str(e)}'), 500
