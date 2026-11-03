# backend/services/verification/mock_provider.py
import re
from datetime import datetime
from typing import Tuple
from .base import VerificationProvider


class MockVerificationProvider(VerificationProvider):
    """离线/本地开发模拟核验提供商

    采用国家标准 GB 11643-1999 二代身份证18位编码规则及校验码算法。
    """

    # 18位身份证权重
    WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    CHECK_CODES = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

    def verify_id_card(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        real_name = (real_name or '').strip()
        id_card_no = (id_card_no or '').strip().upper()

        if not real_name or len(real_name) < 2 or len(real_name) > 15:
            return False, '请输入正确的真实姓名（2-15个字符）'

        # 检查是否为中文姓名（允许含少数民族间隔符 ·）
        if not re.match(r'^[一-龥·]{2,15}$', real_name):
            return False, '真实姓名必须为中文汉字'

        # 18位格式匹配
        if not re.match(r'^\d{17}[\dX]$', id_card_no):
            return False, '身份证号码格式不正确（必须为18位）'

        # 出生日期合理性校验 (第7-14位)
        birth_str = id_card_no[6:14]
        try:
            birth_date = datetime.strptime(birth_str, '%Y%m%d')
            # 年龄在 18 ~ 100 岁之间
            now = datetime.now()
            age = now.year - birth_date.year - ((now.month, now.day) < (birth_date.month, birth_date.day))
            if age < 18:
                return False, '根据相关法规，未满18周岁暂不支持认证'
            if age > 100:
                return False, '身份证出生年份不合理'
        except ValueError:
            return False, '身份证包含无效的出生日期'

        # ISO 7064:1983.MOD 11-2 模11校验码计算
        total = sum(int(id_card_no[i]) * self.WEIGHTS[i] for i in range(17))
        expected_check = self.CHECK_CODES[total % 11]

        if id_card_no[17] != expected_check:
            return False, '身份证校验码不正确，请仔细核对身份证号'

        return True, '认证成功（本地合规校验通过）'
