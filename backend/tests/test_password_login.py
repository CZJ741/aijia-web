import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User
from routes.auth import auth_bp
from utils.password import hash_password


class PasswordLoginTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.config['USER_TOKEN_SECRET'] = 'test-user-token-secret'
        db.init_app(self.app)
        self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _post_login(self, phone, password):
        return self.client.post('/api/auth/password-login', json={
            'phone': phone,
            'password': password
        })

    @patch('utils.sms_service.sms_service.verify_code', return_value=True)
    def test_register_then_login_with_default_password(self, _mock_verify):
        res = self.client.post('/api/auth/verify-register', json={
            'phone': '13900000001',
            'code': '123456'
        })
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json['data']['token'])

        res2 = self._post_login('13900000001', '11111')
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.json['code'], 0)
        self.assertEqual(res2.json['data']['user']['phone'], '13900000001')

    def test_wrong_password_rejected(self):
        with self.app.app_context():
            db.session.add(User(phone='13900000002',
                                password_hash=hash_password('11111')))
            db.session.commit()

        res = self._post_login('13900000002', '22222')
        self.assertEqual(res.status_code, 401)
        self.assertIn('手机号或密码错误', res.json['msg'])

    def test_unregistered_phone_rejected(self):
        res = self._post_login('13900000003', '11111')
        self.assertEqual(res.status_code, 404)
        self.assertIn('还未注册', res.json['msg'])

    def test_legacy_user_initialized_on_first_default_login(self):
        # 历史上没有密码哈希的账号：默认密码可登录，登录后立即写入哈希
        with self.app.app_context():
            db.session.add(User(phone='13900000004'))
            db.session.commit()

        res = self._post_login('13900000004', '11111')
        self.assertEqual(res.status_code, 200)

        with self.app.app_context():
            user = User.query.filter_by(phone='13900000004').first()
            self.assertTrue(user.password_hash)

        # 初始化之后，非默认密码依然被拒
        res2 = self._post_login('13900000004', '22222')
        self.assertEqual(res2.status_code, 401)

        res3 = self._post_login('13900000004', '11111')
        self.assertEqual(res3.status_code, 200)

    def test_empty_password_rejected(self):
        res = self._post_login('13900000005', '')
        self.assertEqual(res.status_code, 400)


class ResetPasswordTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.config['USER_TOKEN_SECRET'] = 'test-user-token-secret'
        db.init_app(self.app)
        self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            db.session.add(User(phone='13700000001',
                                password_hash=hash_password('old-password'),
                                token_version=5))
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _post_reset(self, phone, code, password):
        return self.client.post('/api/auth/reset-password', json={
            'phone': phone, 'code': code, 'password': password
        })

    @patch('utils.sms_service.sms_service.verify_code', return_value=True)
    def test_reset_with_valid_code_sets_new_password(self, _mock_verify):
        res = self._post_reset('13700000001', '123456', 'newpass')
        self.assertEqual(res.status_code, 200)

        login = self.client.post('/api/auth/password-login', json={
            'phone': '13700000001', 'password': 'newpass'
        })
        self.assertEqual(login.status_code, 200)

        old = self.client.post('/api/auth/password-login', json={
            'phone': '13700000001', 'password': 'old-password'
        })
        self.assertEqual(old.status_code, 401)

    @patch('utils.sms_service.sms_service.verify_code', return_value=True)
    def test_reset_invalidates_existing_tokens(self, _mock_verify):
        self._post_reset('13700000001', '123456', 'newpass')
        with self.app.app_context():
            self.assertEqual(User.query.filter_by(phone='13700000001').first().token_version, 6)

    @patch('utils.sms_service.sms_service.verify_code', return_value=False)
    def test_reset_rejects_wrong_code(self, _mock_verify):
        res = self._post_reset('13700000001', '000000', 'newpass')
        self.assertEqual(res.status_code, 400)
        self.assertIn('验证码错误', res.json['msg'])

    @patch('utils.sms_service.sms_service.verify_code', return_value=True)
    def test_reset_rejects_too_short_password(self, _mock_verify):
        res = self._post_reset('13700000001', '123456', '123')
        self.assertEqual(res.status_code, 400)

    @patch('utils.sms_service.sms_service.verify_code', return_value=True)
    def test_reset_rejects_unregistered_phone(self, _mock_verify):
        res = self._post_reset('13700000009', '123456', 'newpass')
        self.assertEqual(res.status_code, 404)


if __name__ == '__main__':
    unittest.main()
