# backend/tests/test_verification.py
import pytest
from services.verification.mock_provider import MockVerificationProvider
from services.verification.service import VerificationService


def test_mock_verification_success():
    provider = MockVerificationProvider()
    # 构造一个符合校验算法的测试用例 (110101199003072379)
    # 计算校验码：
    # 1 1 0 1 0 1 1 9 9 0 0 3 0 7 2 3 7 -> 7*1+9*1+10*0+5*1+8*0+4*1+2*1+1*9+6*9+3*0+7*0+9*3+10*0+5*7+8*2+4*3+2*7
    # 7+9+0+5+0+4+2+9+54+0+0+27+0+35+16+12+14 = 194
    # 194 % 11 = 7 -> CHECK_CODES[7] = '5'
    test_id = '110101199003072375'
    ok, msg = provider.verify_id_card('张三', test_id)
    assert ok is True
    assert '通过' in msg


def test_mock_verification_invalid_name():
    provider = MockVerificationProvider()
    ok, msg = provider.verify_id_card('John Doe', '110101199003072375')
    assert ok is False
    assert '中文汉字' in msg


def test_mock_verification_invalid_id_length():
    provider = MockVerificationProvider()
    ok, msg = provider.verify_id_card('张三', '123456')
    assert ok is False
    assert '18位' in msg


def test_mock_verification_invalid_check_code():
    provider = MockVerificationProvider()
    ok, msg = provider.verify_id_card('张三', '110101199003072370')
    assert ok is False
    assert '校验码不正确' in msg


def test_service_mask_and_hash():
    service = VerificationService()
    masked = service.mask_id_card('110101199003072375')
    assert masked == '110101********2375'

    h = service.hash_id_card('110101199003072375')
    assert len(h) == 64
