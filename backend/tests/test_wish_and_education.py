import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask
from models import db, User, Notice, NoticeWish
from routes.user import user_bp
from routes.notice import notice_bp


class WishAndEducationTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(self.app)
        self.app.register_blueprint(user_bp, url_prefix='/api/user')
        self.app.register_blueprint(notice_bp, url_prefix='/api/notice')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.user = User(phone='13900000001', name='User1')
            self.other_user = User(phone='13900000002', name='User2')
            db.session.add_all([self.user, self.other_user])
            db.session.commit()

            self.notice = Notice(
                user_id=self.other_user.id,
                phone='13900000002',
                name='女嘉宾',
                gender='女',
                age=25,
                education='本科',
                income='10-20万'
            )
            db.session.add(self.notice)
            db.session.commit()
            self.notice_id = self.notice.id
            self.user_id = self.user.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_education_in_notice(self):
        with self.app.app_context():
            n = db.session.get(Notice, self.notice_id)
            d = n.to_dict()
            self.assertEqual(d.get('education'), '本科')

    def test_toggle_and_get_wishes(self):
        headers = {'X-User-Id': str(self.user_id)}

        # 1. 初始意愿列表为空
        res = self.client.get('/api/user/wishes', headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json['data']['notices']), 0)

        # 2. 加入意愿
        toggle_res = self.client.post('/api/user/wish/toggle', headers=headers, json={'noticeId': self.notice_id})
        self.assertEqual(toggle_res.status_code, 200)
        self.assertTrue(toggle_res.json['data']['isWished'])

        # 3. 查看意愿列表
        res2 = self.client.get('/api/user/wishes', headers=headers)
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(len(res2.json['data']['notices']), 1)
        self.assertEqual(res2.json['data']['notices'][0]['name'], '女嘉宾')
        self.assertEqual(res2.json['data']['notices'][0]['education'], '本科')

        # 4. 再次 toggle 移出意愿
        toggle_res2 = self.client.post('/api/user/wish/toggle', headers=headers, json={'noticeId': self.notice_id})
        self.assertEqual(toggle_res2.status_code, 200)
        self.assertFalse(toggle_res2.json['data']['isWished'])

        # 5. 意愿列表再次为空
        res3 = self.client.get('/api/user/wishes', headers=headers)
        self.assertEqual(res3.status_code, 200)
        self.assertEqual(len(res3.json['data']['notices']), 0)


if __name__ == '__main__':
    unittest.main()
