# backend/routes/admin/importer.py
"""智能文本提取与入库。"""
from datetime import datetime

from flask import jsonify, request

from models import Notice, db
from services.extract_service import extract_key_values
from services.notice_fields import extracted_notice_values

from . import admin_bp
from .common import admin_or_init_pwd_required


@admin_bp.route('/extractPreview', methods=['POST'])
@admin_or_init_pwd_required
def extract_preview():
    """智能文本解析预览（仅提取解析字段，不入库）"""
    data = request.get_json() or {}
    text = data.get('text', '')
    if not text:
        return jsonify(code=400, msg='文本内容不能为空'), 400

    extracted = extract_key_values(text)

    phone = extracted.get('phone', '')
    existing_notice = None
    if phone:
        existing = Notice.query.filter_by(phone=phone).first()
        if existing:
            existing_notice = {'id': existing.id, 'name': existing.name}

    return jsonify(code=0, msg='提取成功', data={
        'extracted': extracted,
        'isExisting': existing_notice is not None,
        'existingNotice': existing_notice
    })


@admin_bp.route('/extractAndImport', methods=['POST'])
@admin_or_init_pwd_required
def extract_and_import():
    """从长文本或确认后的字段直接入库。

    入参支持：
    1. {"text": "..."} — 后端自动先提取再入库
    2. {"notice": {...}} — 前端预览确认/微调后的字段直接入库
    """
    data = request.get_json() or {}
    if 'notice' in data and isinstance(data['notice'], dict):
        extracted = data['notice']
    else:
        text = data.get('text', '')
        if not text:
            return jsonify(code=400, msg='文本内容不能为空'), 400
        extracted = extract_key_values(text)

    # 必填校验：姓名、性别
    if not extracted.get('name'):
        return jsonify(code=400, msg='未识别到姓名，请检查格式', data={'extracted': extracted}), 400
    if not extracted.get('gender'):
        return jsonify(code=400, msg='未识别到性别，请检查格式', data={'extracted': extracted}), 400

    phone = extracted.get('phone', '')
    if phone:
        existing = Notice.query.filter_by(phone=phone).first()
        if existing:
            return jsonify(code=409, msg=f'该手机号已存在启事: {existing.name}',
                           data={'extracted': extracted, 'existingId': existing.id}), 409

    now = datetime.utcnow()
    notice = Notice(
        user_id=0,
        source='import',
        created_at=now,
        updated_at=now,
        **extracted_notice_values(extracted)
    )
    db.session.add(notice)
    db.session.commit()

    return jsonify(code=0, msg='导入成功', data={
        'noticeId': notice.id,
        'extracted': extracted
    })
