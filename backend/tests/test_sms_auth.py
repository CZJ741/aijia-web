import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User
from routes.auth import auth_bp
from utils.sms_service import _SMS_CACHE


class SmsAuthTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(self.app)
        self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            # 预置一个已注册用户
            u = User(phone='13800000001', name='Existing')
            db.session.add(u)
            db.session.commit()
            self.user_id = u.id

        _SMS_CACHE.clear()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
        _SMS_CACHE.clear()

    @patch('utils.sms_service.sms_service.send_code', return_value=(True, '验证码已发送'))
    def test_send_sms_register_scene(self, mock_send):
        # 1. 已注册手机号申请注册验证码 -> 拦截
        res = self.client.post('/api/auth/send-sms', json={'phone': '13800000001', 'type': 'register'})
        self.assertEqual(res.status_code, 400)
        self.assertIn('该手机号已注册', res.json['msg'])

        # 2. 未注册手机号申请注册验证码 -> 成功
        res2 = self.client.post('/api/auth/send-sms', json={'phone': '13800000002', 'type': 'register'})
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.json['code'], 0)

    @patch('utils.sms_service.sms_service.send_code', return_value=(True, '验证码已发送'))
    def test_send_sms_delete_account_scene(self, mock_send):
        # 1. 未注册手机号申请注销验证码 -> 拦截 404
        res = self.client.post('/api/auth/send-sms', json={'phone': '13800000002', 'type': 'delete_account'})
        self.assertEqual(res.status_code, 404)

        # 2. 已注册手机号但登录态不匹配 -> 拦截 403
        res2 = self.client.post(
            '/api/auth/send-sms',
            headers={'X-User-Id': '9999'},
            json={'phone': '13800000001', 'type': 'delete_account'}
        )
        self.assertEqual(res2.status_code, 403)

        # 3. 已注册手机号且登录态匹配 -> 发送成功
        res3 = self.client.post(
            '/api/auth/send-sms',
            headers={'X-User-Id': str(self.user_id)},
            json={'phone': '13800000001', 'type': 'delete_account'}
        )
        self.assertEqual(res3.status_code, 200)
        self.assertEqual(res3.json['code'], 0)


if __name__ == '__main__':
    unittest.main()

