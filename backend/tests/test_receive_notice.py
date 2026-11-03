import unittest
import json
from app import create_app
from models.database import db
from models.notice import Notice
from models.pending_notice import PendingNotice


class TestNoticeReceiveAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        # 测试环境显式注入开放接口 Token，避免依赖真实密钥
        self.app.config.setdefault('OPEN_API_TOKEN', 'test-open-api-token')
        self.client = self.app.test_client()

    def test_missing_channel_header(self):
        res = self.client.post('/api/notice/receive', json={"name": "测试"})
        self.assertEqual(res.status_code, 403)
        data = res.get_json()
        self.assertIn('渠道校验失败', data['msg'])

    def test_missing_auth_header(self):
        res = self.client.post('/api/notice/receive',
                               headers={'Channel': 'aibao'},
                               json={"name": "测试"})
        self.assertEqual(res.status_code, 401)
        data = res.get_json()
        self.assertIn('缺少授权凭证', data['msg'])

    def test_invalid_token(self):
        res = self.client.post('/api/notice/receive',
                               headers={
                                   'Channel': 'aibao',
                                   'Authorization': 'Bearer wrong_token'
                               },
                               json={"name": "测试"})
        self.assertEqual(res.status_code, 401)
        data = res.get_json()
        self.assertIn('无效的授权 Token', data['msg'])

    def test_successful_receive_single_and_duplicate_phone(self):
        token = self.app.config.get('OPEN_API_TOKEN') or 'test-open-api-token'
        headers = {
            'Channel': 'aibao',
            'Authorization': f'Bearer {token}'
        }
        test_phone = '13988889999'

        # 第一次插入
        payload1 = {
            "name": "张三",
            "phone": test_phone,
            "gender": "男",
            "age": 28,
            "occupation": "程序员",
            "housingLocation": "本地",
            "remark": "性格开朗"
        }
        res1 = self.client.post('/api/notice/receive', headers=headers, json=payload1)
        self.assertEqual(res1.status_code, 200)
        data1 = res1.get_json()
        self.assertEqual(data1['code'], 0)
        id1 = data1['data']['pendingIds'][0]

        # 手机号相同，允许重复新增
        payload2 = {
            "name": "张三(副本)",
            "phone": test_phone,
            "gender": "男",
            "age": 29
        }
        res2 = self.client.post('/api/notice/receive', headers=headers, json=payload2)
        self.assertEqual(res2.status_code, 200)
        data2 = res2.get_json()
        self.assertEqual(data2['code'], 0)
        id2 = data2['data']['pendingIds'][0]

        self.assertNotEqual(id1, id2)

        # 清理测试数据（接口现在写入待审区）
        with self.app.app_context():
            PendingNotice.query.filter(PendingNotice.id.in_([id1, id2])).delete()
            db.session.commit()

    def test_successful_receive_batch(self):
        token = self.app.config.get('OPEN_API_TOKEN') or 'test-open-api-token'
        headers = {
            'Channel': 'aibao',
            'Authorization': f'Bearer {token}'
        }
        batch_payload = [
            {"name": "李四", "phone": "13911112222", "gender": "女", "age": 25},
            {"name": "王五", "phone": "13933334444", "gender": "男", "age": 30}
        ]
        res = self.client.post('/api/notice/receive', headers=headers, json=batch_payload)
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data['code'], 0)
        self.assertEqual(data['data']['receivedCount'], 2)
        ids = data['data']['pendingIds']

        # 清理测试数据（接口现在写入待审区）
        with self.app.app_context():
            PendingNotice.query.filter(PendingNotice.id.in_(ids)).delete()
            db.session.commit()


if __name__ == '__main__':
    unittest.main()
