# backend/routes/admin/reports.py
"""UGC 违规举报与内容审查处理。"""
from datetime import datetime

from flask import jsonify, request

from models import Notice, NoticeView, Report, User, db
from utils.admin_auth import admin_required
from utils.pagination import paginate

from . import admin_bp


@admin_bp.route('/reports', methods=['GET'])
@admin_required
def admin_get_reports():
    """获取举报记录列表"""
    status = request.args.get('status')

    query = Report.query
    if status:
        query = query.filter(Report.status == status)

    reports, meta = paginate(query.order_by(Report.created_at.desc()), default_size=20, max_size=50)

    # 一次性取出本页关联的用户与启事，避免逐条查询
    reporter_ids = {r.reporter_id for r in reports if r.reporter_id}
    notice_ids = {r.notice_id for r in reports if r.notice_id}
    reporters = {u.id: u for u in User.query.filter(User.id.in_(reporter_ids)).all()} if reporter_ids else {}
    notices = {n.id: n for n in Notice.query.filter(Notice.id.in_(notice_ids)).all()} if notice_ids else {}
    notice_dicts = {nid: n.to_dict() for nid, n in notices.items()}

    items = []
    for r in reports:
        item = r.to_dict()
        reporter = reporters.get(r.reporter_id)
        notice = notices.get(r.notice_id)
        item['reporterPhone'] = reporter.phone if reporter else ''
        item['reporterName'] = reporter.name if reporter else ''
        item['noticeName'] = notice.name if notice else '[已下架/删除]'
        item['noticePhone'] = notice.phone if notice else ''
        item['noticeGender'] = notice.gender if notice else ''
        item['noticeAge'] = notice.age if notice else 0
        item['noticeUserId'] = notice.user_id if notice else 0
        item['noticeRemark'] = notice.remark if notice else ''
        item['noticeImages'] = notice_dicts.get(r.notice_id, {}).get('images', []) if notice else []
        items.append(item)

    return jsonify(code=0, data={**meta, 'reports': items})


@admin_bp.route('/reports/<int:report_id>/handle', methods=['POST'])
@admin_required
def admin_handle_report(report_id):
    """处理举报：下架启事 (take_down) 或驳回举报 (reject)"""
    report = Report.query.get(report_id)
    if not report:
        return jsonify(code=404, msg='举报记录不存在'), 404

    data = request.get_json() or {}
    action = data.get('action')  # 'take_down' or 'reject'
    remark = data.get('remark', '')

    if action not in ('take_down', 'reject'):
        return jsonify(code=400, msg='处理动作无效'), 400

    report.handled_at = datetime.utcnow()
    report.handle_result = remark or ('违规已下架处理' if action == 'take_down' else '经核实不构成违规，驳回举报')

    if action == 'take_down':
        report.status = 'resolved'
        # 联动下架/删除启事及浏览记录
        notice = Notice.query.get(report.notice_id)
        if notice:
            NoticeView.query.filter_by(notice_id=notice.id).delete()
            db.session.delete(notice)
    else:
        report.status = 'rejected'

    db.session.commit()
    return jsonify(code=0, msg='处理完成', data=report.to_dict())
