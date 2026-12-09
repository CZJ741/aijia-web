import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User, Notice
from routes.user import user_bp
from routes.notice import notice_bp
from routes.auth import auth_bp


class UserNameTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://'
        self.app.config['USER_TOKEN_SECRET'] = 'test-user-token-secret'
        db.init_app(self.app)
        self.app.register_blueprint(user_bp, url_prefix='/api/user')
        self.app.register_blueprint(notice_bp, url_prefix='/api/notice')
        self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    @patch('routes.auth.sms_service.verify_code', return_value=True)
    @patch('utils.wechat_security.WeChatSecurity.check_text', return_value=(True, ''))
    def test_registration_publish_and_rename_are_independent(self, security, sms):
        phone = '13800138000'
        db.session.add(Notice(phone=phone, name='Other person'))
        db.session.commit()
        response = self.client.post('/api/auth/verify-register', json={'phone': phone, 'code': '123456'})
        user_data = response.json['data']['user']
        self.assertEqual(user_data['name'], phone)
        headers = {'X-User-Id': str(user_data['id'])}
        payload = dict(phone='13900139000', name='Notice subject', gender='M', age=30,
                       housingLocation='Local', publisherRole='Friend', images=[])
        response = self.client.post('/api/notice/publish', headers=headers, json=payload)
        self.assertEqual(response.status_code, 200)
        notice_id = int(response.json['data']['noticeId'])
        self.assertEqual(db.session.get(User, user_data['id']).name, phone)
        response = self.client.post('/api/user/profile', headers=headers, json={'name': ' My name '})
        self.assertEqual(response.json['data']['user']['name'], 'My name')
        self.assertEqual(db.session.get(Notice, notice_id).name, 'Notice subject')
        self.client.post('/api/notice/publish', headers=headers, json=payload)
        self.assertEqual(db.session.get(User, user_data['id']).name, 'My name')
        for name in ['', '   ', 'x' * 21, 123]:
            response = self.client.post('/api/user/profile', headers=headers, json={'name': name})
            self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post('/api/user/profile', json={'name': 'Anonymous'}).status_code, 401)

        # 验证重复注册拦截
        re_register_resp = self.client.post('/api/auth/verify-register', json={'phone': phone, 'code': '123456'})
        self.assertEqual(re_register_resp.status_code, 400)
        self.assertEqual(re_register_resp.json['msg'], '该手机号已注册，请直接登录')


if __name__ == '__main__':
    unittest.main()
