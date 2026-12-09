# backend/models/sms_code.py
"""短信验证码存储。

验证码放在数据库而不是进程内存：生产环境 gunicorn 多 worker 时，
「在 A 进程发码、B 进程校验」会必然失败，登录链路会随机报验证码错误。
"""
from datetime import datetime

from .database import db


class SmsCode(db.Model):
    __tablename__ = 'sms_codes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(11), unique=True, nullable=False, index=True)
    code = db.Column(db.String(10), default='')
    expire_at = db.Column(db.DateTime, nullable=True)
    send_at = db.Column(db.DateTime, nullable=True)
    attempts = db.Column(db.Integer, default=0)          # 当前验证码已输错次数
    send_date = db.Column(db.String(10), default='')     # 发送计数所属日期（YYYY-MM-DD）
    send_count = db.Column(db.Integer, default=0)        # 当日发送次数
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
