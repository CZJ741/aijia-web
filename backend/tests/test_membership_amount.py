import unittest

from flask import Flask

import routes.membership as membership_module
from models import MembershipOrder, User, db
from routes.membership import membership_bp


class MembershipAmountTests(unittest.TestCase):
    """订单金额必须统一按「分」入库。"""

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite://'
        db.init_app(self.app)
        self.app.register_blueprint(membership_bp, url_prefix='/api/membership')
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

        self.user = User(phone='13800138001', name='测试用户')
        db.session.add(self.user)
        db.session.commit()

        self._original_is_configured = membership_module.wechat_pay.is_configured
        membership_module.wechat_pay.is_configured = lambda: False
        self.client = self.app.test_client()

    def tearDown(self):
        membership_module.wechat_pay.is_configured = self._original_is_configured
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_purchase_stores_amount_in_cents(self):
        res = self.client.post(
            '/api/membership/purchase',
            json={'type': 'member'},
            headers={'X-User-Id': str(self.user.id)}
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['code'], 0)

        order = MembershipOrder.query.filter_by(order_no=data['data']['orderNo']).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.amount, 1)  # 0.01 元 = 1 分

    def test_h5_purchase_stores_amount_in_cents(self):
        res = self.client.post(
            '/api/membership/h5-purchase',
            json={'type': 'vip', 'userId': str(self.user.id)}
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['code'], 0)

        order = MembershipOrder.query.filter_by(order_no=data['data']['orderNo']).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.amount, 2)  # 0.02 元 = 2 分


if __name__ == '__main__':
    unittest.main()
