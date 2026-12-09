# backend/models/user.py
from .database import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    openid = db.Column(db.String(64), default='', index=True)
    phone = db.Column(db.String(11), unique=True, nullable=False, index=True)
    name = db.Column(db.String(20), default='')
    gender = db.Column(db.String(2), default='')
    birthday = db.Column(db.String(10), default='')
    occupation = db.Column(db.String(50), default='')
    income = db.Column(db.Numeric(6, 1), nullable=True)  # 年收入（万元/年）
    is_public_sector = db.Column(db.Boolean, default=False)
    height = db.Column(db.Integer, default=0)
    weight = db.Column(db.Integer, default=0)

    # 登录令牌版本号：退出登录 / 强制下线时自增，令已签发的旧 Token 立即失效
    token_version = db.Column(db.Integer, nullable=False, default=1)

    # 登录密码（仅存哈希；注册后自动生成默认密码）
    password_hash = db.Column(db.String(255), nullable=False, default='')

    # 会员
    membership_type = db.Column(db.String(10), default='free')  # free / member / vip
    membership_expire = db.Column(db.DateTime, nullable=True)

    # 配额
    monthly_notice_count = db.Column(db.Integer, default=0)
    daily_notice_count = db.Column(db.Integer, default=0)
    last_reset_month = db.Column(db.String(7), default='')
    last_reset_day = db.Column(db.String(10), default='')

    # 时间
    last_login_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 实名认证
    is_verified = db.Column(db.SmallInteger, default=0, index=True)  # 0: 未认证, 1: 已认证
    id_card_name = db.Column(db.String(20), default='')  # 真实姓名
    id_card_no_masked = db.Column(db.String(30), default='')  # 脱敏身份证号（如 420106********1234）
    id_card_no_hash = db.Column(db.String(64), default='', index=True)  # SHA256 防一证多绑
    verified_at = db.Column(db.DateTime, nullable=True)  # 认证通过时间

    def to_dict(self):
        # 姓名脱敏展示：张三 -> 张*，欧阳六 -> 欧**
        masked_real_name = ''
        if self.id_card_name:
            if len(self.id_card_name) <= 1:
                masked_real_name = self.id_card_name
            elif len(self.id_card_name) == 2:
                masked_real_name = self.id_card_name[0] + '*'
            else:
                masked_real_name = self.id_card_name[0] + '*' * (len(self.id_card_name) - 2) + self.id_card_name[-1]

        return {
            'id': self.id,
            'phone': self.phone,
            'name': self.name or self.phone,
            'gender': self.gender,
            'birthday': self.birthday,
            'occupation': self.occupation,
            'income': float(self.income) if self.income is not None else None,
            'isPublicSector': self.is_public_sector,
            'height': self.height,
            'weight': self.weight,
            'membershipType': self.membership_type,
            'membershipExpire': self.membership_expire.isoformat() if self.membership_expire else None,
            'isVerified': bool(self.is_verified),
            'idCardNameMasked': masked_real_name,
            'idCardNoMasked': self.id_card_no_masked or '',
            'verifiedAt': self.verified_at.isoformat() if self.verified_at else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }
