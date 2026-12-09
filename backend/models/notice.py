# backend/models/notice.py
import json
from .database import db
from datetime import datetime


class Notice(db.Model):
    __tablename__ = 'notices'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    # 0 表示系统导入（无对应用户），因此不声明外键约束
    user_id = db.Column(db.Integer, default=0, index=True)
    phone = db.Column(db.String(11), default='', index=True)
    name = db.Column(db.String(20), default='')
    nickname = db.Column(db.String(50), default='')
    gender = db.Column(db.String(2), default='')
    age = db.Column(db.Integer, default=0)
    social_account = db.Column(db.String(100), default='')
    occupation = db.Column(db.String(50), default='')
    income = db.Column(db.Numeric(6, 1), nullable=True)  # 年收入（万元/年）
    education = db.Column(db.String(20), default='')  # 学历（高中及以下、大专、本科、硕士、博士等）
    is_public_sector = db.Column(db.Boolean, default=False)
    height = db.Column(db.Integer, default=0)
    weight = db.Column(db.Integer, default=0)
    # 发布人关系（本人、父母、亲戚、朋友）
    publisher_role = db.Column(db.String(20), default='本人')
    # 工作城市（自由文本）
    work_city = db.Column(db.String(50), default='')
    # 房产城市（自由文本）
    housing_location = db.Column(db.String(50), default='')
    images = db.Column(db.Text, default='[]')  # JSON array of image URLs, up to 9
    source = db.Column(db.String(20), default='user')  # user / seed / import
    view_count = db.Column(db.Integer, default=0)  # 公开浏览量（详情被打开的次数）
    remark = db.Column(db.Text, default='')
    # 卡片展示样式：ticket=缘分票券（默认）/ letter=信笺启事
    card_style = db.Column(db.String(20), default='ticket', server_default='ticket')

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self, is_publisher_verified=None):
        images_list = []
        if self.images:
            try:
                images_list = json.loads(self.images) if isinstance(self.images, str) else self.images
            except Exception:
                images_list = []

        return {
            'id': self.id,
            '_id': str(self.id),          # 兼容前端
            'userId': str(self.user_id),
            'publisherRole': self.publisher_role or '本人',
            'isPublisherVerified': bool(is_publisher_verified) if is_publisher_verified is not None else False,
            'phone': self.phone,
            'name': self.name,
            'nickname': self.nickname,
            'gender': self.gender,
            'age': self.age or 0,
            'socialAccount': self.social_account or '',
            'workCity': self.work_city or '',
            'housingLocation': self.housing_location or '',
            'occupation': self.occupation,
            'income': float(self.income) if self.income is not None else None,
            'education': self.education or '',
            'isPublicSector': self.is_public_sector,
            'height': self.height,
            'weight': self.weight,
            'images': images_list,
            'viewCount': self.view_count or 0,
            'source': self.source,
            'remark': self.remark or '',
            'cardStyle': self.card_style or 'ticket',
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }



