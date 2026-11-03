# backend/services/verification/service.py
import hashlib
from typing import Tuple
from config import Config
from .base import VerificationProvider
from .aliyun_provider import AliyunVerificationProvider
from .mock_provider import MockVerificationProvider


class VerificationService:
    """实名认证服务管理门面（单例/工厂注入模式）"""

    def __init__(self, provider: VerificationProvider = None):
        if provider:
            self._provider = provider
        else:
            # 依赖注入：根据环境变量配置实例化对应 Provider
            ak = Config.ALIBABA_CLOUD_ACCESS_KEY_ID
            sk = Config.ALIBABA_CLOUD_ACCESS_KEY_SECRET
            scene_id = Config.ALIBABA_CLOUD_CLOUDAUTH_SCENE_ID
            appcode = Config.ALIYUN_ID_VERIFY_APPCODE

            if (ak and sk) or appcode:
                self._provider = AliyunVerificationProvider(
                    access_key_id=ak,
                    access_key_secret=sk,
                    scene_id=scene_id,
                    appcode=appcode
                )
            else:
                self._provider = MockVerificationProvider()

    def verify(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        """执行核验"""
        return self._provider.verify_id_card(real_name, id_card_no)

    @staticmethod
    def mask_id_card(id_card_no: str) -> str:
        """脱敏身份证号：前6位和后4位可见，中间8位用*遮盖 (例如 420106********1234)"""
        s = (id_card_no or '').strip()
        if len(s) == 18:
            return s[:6] + '*' * 8 + s[14:]
        elif len(s) > 10:
            return s[:4] + '*' * (len(s) - 8) + s[-4:]
        return s

    @staticmethod
    def hash_id_card(id_card_no: str) -> str:
        """SHA-256 哈希计算，用于不可逆且唯一的数据库排重"""
        s = (id_card_no or '').strip().upper()
        return hashlib.sha256(s.encode('utf-8')).hexdigest()


# 默认单例
verification_service = VerificationService()
