# backend/models/notice_wish.py
"""用户心动/意愿清单模型"""
from datetime import datetime
from .database import db


class NoticeWish(db.Model):
    """用户心动/意愿启事关联表"""
    __tablename__ = 'notice_wishes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    notice_id = db.Column(db.Integer, db.ForeignKey('notices.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # 联合唯一索引，防重复添加
    __table_args__ = (
        db.UniqueConstraint('user_id', 'notice_id', name='uq_user_notice_wish'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'noticeId': self.notice_id,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
