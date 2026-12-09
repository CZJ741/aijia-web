# backend/models/pending_notice.py
import json
from datetime import datetime
from .database import db


class PendingNotice(db.Model):
    """第三方渠道同步或待审核启事暂存表"""
    __tablename__ = 'pending_notices'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    channel = db.Column(db.String(50), default='aibao', index=True)
    phone = db.Column(db.String(11), default='', index=True)
    name = db.Column(db.String(20), default='')
    nickname = db.Column(db.String(50), default='')
    gender = db.Column(db.String(2), default='')
    age = db.Column(db.Integer, default=0)
    social_account = db.Column(db.String(100), default='')
    occupation = db.Column(db.String(50), default='')
    income = db.Column(db.Numeric(6, 1), nullable=True)  # 年收入（万元/年）
    education = db.Column(db.String(20), default='')
    is_public_sector = db.Column(db.Boolean, default=False)
    height = db.Column(db.Integer, default=0)
    weight = db.Column(db.Integer, default=0)
    publisher_role = db.Column(db.String(20), default='本人')
    work_city = db.Column(db.String(50), default='')  # 工作城市（自由文本）
    housing_location = db.Column(db.String(50), default='')  # 房产城市（自由文本）
    images = db.Column(db.Text, default='[]')
    remark = db.Column(db.Text, default='')
    raw_data = db.Column(db.Text, default='')  # 原始推送报文或备注

    # 审核状态: pending(待审), approved(已入库), rejected(已拒绝)
    status = db.Column(db.String(20), default='pending', index=True)
    notice_id = db.Column(db.Integer, default=0)  # 入库后关联的 notices.id
    reject_reason = db.Column(db.String(255), default='')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        images_list = []
        if self.images:
            try:
                images_list = json.loads(self.images) if isinstance(self.images, str) else self.images
            except Exception:
                images_list = []

        return {
            'id': self.id,
            'channel': self.channel,
            'phone': self.phone,
            'name': self.name,
            'nickname': self.nickname,
            'gender': self.gender,
            'age': self.age,
            'socialAccount': self.social_account,
            'occupation': self.occupation,
            'income': float(self.income) if self.income is not None else None,
            'education': self.education or '',
            'isPublicSector': self.is_public_sector,
            'height': self.height,
            'weight': self.weight,
            'publisherRole': self.publisher_role or '本人',
            'workCity': self.work_city or '',
            'housingLocation': self.housing_location or '',
            'images': images_list,
            'remark': self.remark or '',
            'status': self.status,
            'noticeId': self.notice_id,
            'rejectReason': self.reject_reason or '',
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'reviewedAt': self.reviewed_at.isoformat() if self.reviewed_at else None
        }
