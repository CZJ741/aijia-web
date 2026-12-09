import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from models import SmsCode, db
from utils.sms_service import (
    CODE_EXPIRE_SECONDS,
    _utc_from_ts,
    _utc_now,
    _utc_ts,
    sms_service,
)


class SmsCodeStoreTests(unittest.TestCase):
    """验证码落库、过期、错误次数与发送频控。"""

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(self.app)
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def _save(self, phone, code='123456'):
        sms_service._save_code(phone, code, _utc_ts())

    def test_verify_success_consumes_code(self):
        self._save('13800000001')
        self.assertTrue(sms_service.verify_code('13800000001', '123456'))
        # 用过的验证码不能复用
        self.assertFalse(sms_service.verify_code('13800000001', '123456'))

    def test_expired_code_rejected(self):
        record = SmsCode(
            phone='13800000002',
            code='123456',
            expire_at=_utc_from_ts(_utc_ts() - 10),
            send_at=_utc_from_ts(_utc_ts() - CODE_EXPIRE_SECONDS - 10),
            send_date=_utc_now().strftime('%Y-%m-%d'),
            send_count=1,
            attempts=0,
        )
        db.session.add(record)
        db.session.commit()
        self.assertFalse(sms_service.verify_code('13800000002', '123456'))

    def test_code_invalidated_after_max_attempts(self):
        self._save('13800000003')
        for _ in range(5):
            self.assertFalse(sms_service.verify_code('13800000003', '000000'))

        # 错误次数用尽后，即使输对也不再通过
        self.assertFalse(sms_service.verify_code('13800000003', '123456'))

    def test_send_interval_blocks_resend(self):
        now = _utc_ts()
        sms_service._save_code('13800000004', '123456', now)

        allowed, reason = sms_service._check_send_allowed('13800000004', now + 1)
        self.assertFalse(allowed)
        self.assertIn('频繁', reason)

        allowed, _ = sms_service._check_send_allowed('13800000004', now + 61)
        self.assertTrue(allowed)


if __name__ == '__main__':
    unittest.main()
