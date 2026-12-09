import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from models import Notice, db
from routes.notice import notice_bp
from services import view_counter


class NoticeViewCountTests(unittest.TestCase):
    def setUp(self):
        view_counter.reset()
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://'
        db.init_app(self.app)
        self.app.register_blueprint(notice_bp, url_prefix='/api/notice')
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

        notice = Notice(name='测试启事', user_id=99)
        db.session.add(notice)
        db.session.commit()
        self.notice_id = notice.id

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def _post_view(self, notice_id, ip='1.1.1.1'):
        return self.app.test_client().post(
            '/api/notice/view',
            json={'noticeId': notice_id},
            environ_base={'REMOTE_ADDR': ip}
        )

    def test_first_view_increments(self):
        res = self._post_view(self.notice_id)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()['data']['viewCount'], 1)

    def test_same_viewer_within_window_counts_once(self):
        self._post_view(self.notice_id)
        res = self._post_view(self.notice_id)
        self.assertEqual(res.get_json()['data']['viewCount'], 1)

    def test_different_viewers_accumulate(self):
        self._post_view(self.notice_id, ip='2.2.2.2')
        res = self._post_view(self.notice_id, ip='3.3.3.3')
        self.assertEqual(res.get_json()['data']['viewCount'], 2)

    def test_missing_notice_id_rejected(self):
        res = self._post_view(None)
        self.assertEqual(res.status_code, 400)

    def test_unknown_notice_returns_404(self):
        res = self._post_view(999999)
        self.assertEqual(res.status_code, 404)


class ViewCounterTests(unittest.TestCase):
    def setUp(self):
        view_counter.reset()

    def test_window_expiry_allows_new_count(self):
        self.assertTrue(view_counter.should_count(1, 'u1', now=1000, window=600))
        self.assertFalse(view_counter.should_count(1, 'u1', now=1300, window=600))
        self.assertTrue(view_counter.should_count(1, 'u1', now=1700, window=600))

    def test_scope_is_per_notice_and_viewer(self):
        self.assertTrue(view_counter.should_count(1, 'u1', now=1000))
        self.assertTrue(view_counter.should_count(2, 'u1', now=1000))
        self.assertTrue(view_counter.should_count(1, 'u2', now=1000))


if __name__ == '__main__':
    unittest.main()
