import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from models import User, db
from routes.auth import auth_bp
from routes.user import user_bp
from utils.user_auth import generate_user_token, verify_user_token


class UserTokenTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.config['USER_TOKEN_SECRET'] = 'test-user-token-secret'
        self.app.config['USER_TOKEN_LEGACY_HEADER_ENABLED'] = False
        db.init_app(self.app)
        self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
        self.app.register_blueprint(user_bp, url_prefix='/api/user')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            user = User(phone='13800000009', name='TokenUser')
            db.session.add(user)
            db.session.commit()
            self.user_id = user.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _token(self, **kwargs):
        with self.app.app_context():
            user = db.session.get(User, self.user_id)
            return generate_user_token(user, **kwargs)

    @staticmethod
    def _auth(token):
        return {'Authorization': f'Bearer {token}'}

    def test_token_roundtrip_and_tamper_rejected(self):
        token = self._token()
        payload_b64, signature_b64 = token.split('.', 1)

        with self.app.app_context():
            self.assertIsNotNone(verify_user_token(token))
            self.assertIsNone(verify_user_token('not-a-token'))
            tampered_sig = signature_b64[:-2] + ('AA' if signature_b64[-2:] != 'AA' else 'BB')
            self.assertIsNone(verify_user_token(f'{payload_b64}.{tampered_sig}'))

    def test_expired_token_rejected(self):
        token = self._token(expires_in=-1)
        res = self.client.get('/api/user/wishes', headers=self._auth(token))
        self.assertEqual(res.status_code, 401)

    def test_valid_token_identifies_user(self):
        token = self._token()
        res = self.client.get('/api/user/wishes', headers=self._auth(token))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json['data']['notices'], [])

    def test_logout_revokes_previously_issued_tokens(self):
        old_token = self._token()

        res = self.client.post('/api/auth/logout', headers=self._auth(old_token))
        self.assertEqual(res.status_code, 200)

        # 旧 Token 因版本号变化立即失效
        res = self.client.get('/api/user/wishes', headers=self._auth(old_token))
        self.assertEqual(res.status_code, 401)

        # 重新登录签发的新 Token 可用
        new_token = self._token()
        res = self.client.get('/api/user/wishes', headers=self._auth(new_token))
        self.assertEqual(res.status_code, 200)

    def test_legacy_header_ignored_when_disabled(self):
        res = self.client.get('/api/user/wishes', headers={'X-User-Id': str(self.user_id)})
        self.assertEqual(res.status_code, 401)

    def test_phone_only_login_disabled_when_compat_off(self):
        res = self.client.post('/api/auth/login', json={'phone': '13800000009'})
        self.assertEqual(res.status_code, 410)

    def test_phone_only_login_allowed_in_compat_mode(self):
        self.app.config['USER_TOKEN_LEGACY_HEADER_ENABLED'] = True
        res = self.client.post('/api/auth/login', json={'phone': '13800000009'})
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()['data']['token'])

    @patch('routes.auth.sms_service.verify_code', return_value=True)
    def test_sms_login_issues_working_token(self, _verify):
        res = self.client.post('/api/auth/sms-login', json={
            'phone': '13800000009',
            'code': '123456'
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()['data']
        self.assertTrue(data['token'])
        self.assertEqual(data['user']['id'], self.user_id)

        res = self.client.get('/api/user/wishes', headers=self._auth(data['token']))
        self.assertEqual(res.status_code, 200)

    @patch('routes.auth.sms_service.send_code')
    def test_send_sms_then_login_end_to_end(self, mock_send):
        from utils.sms_service import _utc_ts, sms_service

        def fake_send(phone):
            sms_service._save_code(phone, '654321', _utc_ts())
            return True, '验证码已发送'

        mock_send.side_effect = fake_send

        res = self.client.post('/api/auth/send-sms', json={
            'phone': '13800000009',
            'type': 'login'
        })
        self.assertEqual(res.status_code, 200)

        # 错误验证码不能登录
        res = self.client.post('/api/auth/sms-login', json={
            'phone': '13800000009',
            'code': '000000'
        })
        self.assertEqual(res.status_code, 400)

        res = self.client.post('/api/auth/sms-login', json={
            'phone': '13800000009',
            'code': '654321'
        })
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.get_json()['data']['token'])


if __name__ == '__main__':
    unittest.main()
