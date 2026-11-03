# backend/services/verification/base.py
from abc import ABC, abstractmethod
from typing import Tuple


class VerificationProvider(ABC):
    """实名认证服务提供商抽象接口 (DIP 依赖倒置原则)"""

    @abstractmethod
    def verify_id_card(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        """核验姓名与身份证号是否匹配

        Args:
            real_name: 真实姓名
            id_card_no: 18位二代身份证号码

        Returns:
            Tuple[bool, str]: (是否匹配一致, 提示说明信息/错误信息)
        """
        pass
