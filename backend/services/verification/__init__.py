# backend/services/verification/__init__.py
from .base import VerificationProvider
from .mock_provider import MockVerificationProvider
from .aliyun_provider import AliyunVerificationProvider
from .service import VerificationService, verification_service

__all__ = [
    'VerificationProvider',
    'MockVerificationProvider',
    'AliyunVerificationProvider',
    'VerificationService',
    'verification_service',
]
