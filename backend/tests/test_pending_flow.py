import unittest
import json
import uuid
from app import create_app
from models.database import db
from models.pending_notice import PendingNotice
from models.notice import Notice


class TestPendingAndApproval(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        # 测试环境显式注入开放接口 Token，避免依赖真实密钥
        self.app.config.setdefault('OPEN_API_TOKEN', 'test-open-api-token')
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def test_receive_into_pending_and_batch_approve(self):
        token = self.app.config.get('OPEN_API_TOKEN') or 'test-open-api-token'
        headers = {
            'Channel': 'aibao',
            'Authorization': f'Bearer {token}'
        }

        # 使用唯一手机号确保无历史测试数据干扰
        suffix = uuid.uuid4().hex[:4]
        phone1 = f'13899{suffix[:4]}'
        phone2 = f'13888{suffix[:4]}'

        # 1. 模拟外部端口同步 2 条数据（存入待审区）
        payload = [
            {
                "name": "待审测试A",
                "phone": phone1,
                "gender": "男",
                "age": 27,
                "occupation": "教师"
            },
            {
                "name": "待审测试B",
                "phone": phone2,
                "gender": "女",
                "age": 25,
                "occupation": "医生"
            }
        ]

        res = self.client.post('/api/notice/receive', headers=headers, json=payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['code'], 0)
        pending_ids = data['data']['pendingIds']
        self.assertEqual(len(pending_ids), 2)

        # 验证此时 notices 表中并没有直接入库
        with self.app.app_context():
            n_count = Notice.query.filter(Notice.phone.in_([phone1, phone2])).count()
            self.assertEqual(n_count, 0)

        # 2. 模拟管理员登录
        admin_login_res = self.client.post('/api/admin/login', json={
            "username": self.app.config.get('ADMIN_USERNAME', 'admin'),
            "password": self.app.config.get('ADMIN_PASSWORD', 'admin123')
        })
        self.assertEqual(admin_login_res.status_code, 200)
        admin_token = admin_login_res.get_json()['data']['token']
        admin_headers = {'Authorization': f'Bearer {admin_token}'}

        # 3. 管理员查询待审列表
        list_res = self.client.get('/api/admin/pending-notices?status=pending', headers=admin_headers)
        self.assertEqual(list_res.status_code, 200)
        list_data = list_res.get_json()
        self.assertTrue(any(item['id'] in pending_ids for item in list_data['data']['list']))

        # 4. 管理员批量审核入库
        approve_res = self.client.post('/api/admin/pending-notices/batch-approve',
                                       headers=admin_headers,
                                       json={"ids": pending_ids})
        self.assertEqual(approve_res.status_code, 200)
        self.assertEqual(approve_res.get_json()['code'], 0)

        # 5. 验证此时已正式入库 notices
        with self.app.app_context():
            notices = Notice.query.filter(Notice.phone.in_([phone1, phone2])).all()
            self.assertEqual(len(notices), 2)
            notice_ids = [n.id for n in notices]

            # 清理测试数据
            PendingNotice.query.filter(PendingNotice.id.in_(pending_ids)).delete()
            Notice.query.filter(Notice.id.in_(notice_ids)).delete()
            db.session.commit()


if __name__ == '__main__':
    unittest.main()
