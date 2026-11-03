import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User
from routes.admin import admin_bp
from utils.admin_auth import generate_admin_token


class AdminVerificationResetTests(unittest.TestCase):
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
            is_verified=1,
            id_card_name='张三',
            id_card_no_masked='420106********1234',
            id_card_no_hash='a' * 64,
            verified_at=datetime(2025, 1, 1)
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_reset_clears_all_verification_fields(self):
        response = self.client.delete(f'/api/admin/users/{self.user.id}/verification', headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['code'], 0)

        user = db.session.get(User, self.user.id)
        self.assertEqual(user.is_verified, 0)
        self.assertEqual(user.id_card_name, '')
        self.assertEqual(user.id_card_no_masked, '')
        self.assertEqual(user.id_card_no_hash, '')
        self.assertIsNone(user.verified_at)
        # 昵称由实名自动带入时，恢复为手机号
        self.assertEqual(user.name, '13800138000')
        self.assertFalse(response.json['data']['isVerified'])

    def test_reset_keeps_custom_nickname(self):
        self.user.name = '自定义昵称'
        db.session.commit()

        self.client.delete(f'/api/admin/users/{self.user.id}/verification', headers=self.headers)
        self.assertEqual(db.session.get(User, self.user.id).name, '自定义昵称')

    def test_reset_rejects_unverified_user(self):
        self.user.is_verified = 0
        db.session.commit()

        response = self.client.delete(f'/api/admin/users/{self.user.id}/verification', headers=self.headers)
        self.assertEqual(response.status_code, 400)

    def test_reset_requires_admin_token(self):
        response = self.client.delete(f'/api/admin/users/{self.user.id}/verification')
        self.assertEqual(response.status_code, 401)
        self.assertEqual(db.session.get(User, self.user.id).is_verified, 1)

    def test_reset_releases_id_card_for_reverification(self):
        id_hash = self.user.id_card_no_hash
        other = User(phone='13900139000', name='13900139000')
        db.session.add(other)
        db.session.commit()

        self.client.delete(f'/api/admin/users/{self.user.id}/verification', headers=self.headers)

        # 哈希释放后，同一证件可被其他账号重新认证
        conflict = User.query.filter(User.id_card_no_hash == id_hash, User.id != other.id).first()
        self.assertIsNone(conflict)


if __name__ == '__main__':
    unittest.main()
