import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User
from routes.admin import admin_bp
from utils.admin_auth import generate_admin_token
from utils.password import hash_password, verify_password


class AdminPasswordResetTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://'
        db.init_app(self.app)
        self.app.register_blueprint(admin_bp, url_prefix='/api/admin')
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.client = self.app.test_client()
        self.headers = {'Authorization': f'Bearer {generate_admin_token("admin")}'}

        self.user = User(
            phone='13800138000',
            name='张三',
            password_hash=hash_password('user-own-password'),
            token_version=3,
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_reset_password_back_to_default(self):
        res = self.client.post(
            f'/api/admin/users/{self.user.id}/reset-password', headers=self.headers
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json['code'], 0)

        user = db.session.get(User, self.user.id)
        self.assertTrue(verify_password(user.password_hash, '11111'))
        self.assertFalse(verify_password(user.password_hash, 'user-own-password'))

    def test_reset_password_invalidates_existing_tokens(self):
        before = self.user.token_version
        self.client.post(
            f'/api/admin/users/{self.user.id}/reset-password', headers=self.headers
        )
        self.assertEqual(db.session.get(User, self.user.id).token_version, before + 1)

    def test_reset_password_unknown_user(self):
        res = self.client.post('/api/admin/users/9999/reset-password', headers=self.headers)
        self.assertEqual(res.status_code, 404)

    def test_reset_password_requires_admin_token(self):
        res = self.client.post(f'/api/admin/users/{self.user.id}/reset-password')
        self.assertEqual(res.status_code, 401)


if __name__ == '__main__':
    unittest.main()
