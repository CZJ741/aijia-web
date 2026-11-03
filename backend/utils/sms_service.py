# backend/utils/sms_service.py
"""
腾讯云短信发送服务封装
"""
import logging
import random
import time
from config import Config

logger = logging.getLogger(__name__)

# 内存缓存验证码（key: phone, val: {"code": "123456", "expire_at": timestamp, "send_at": timestamp}）
_SMS_CACHE = {}

# 验证码有效时长（秒）：5分钟
CODE_EXPIRE_SECONDS = 300
# 重新获取间隔（秒）：60秒
SEND_INTERVAL_SECONDS = 60

# 腾讯云短信常见错误码及语义化友好提示映射表
TENCENT_SMS_ERROR_MAP = {
    # 频控与风控限制
    "LimitExceeded.PhoneNumberDailyLimit": "今日该手机号获取验证码次数已达上限，请明天再试",
    "LimitExceeded.PhoneNumberOneHourLimit": "获取验证码过于频繁，请1小时后再试",
    "LimitExceeded.PhoneNumberThirtySecondLimit": "操作过于频繁，请稍后再试",
    "LimitExceeded.DeliveryFrequencyLimit": "发送过于频繁，请稍后再试",
    # 欠费与资源包问题
    "FailedOperation.InsufficientBalanceInSmsPackage": "短信服务暂时不可用，请稍后重试",
    # 签名与模板配置问题
    "FailedOperation.SignatureIncorrectOrUnapproved": "短信服务配置异常，请联系客服处理",
    "FailedOperation.TemplateIncorrectOrUnapproved": "短信服务配置异常，请联系客服处理",
    "FailedOperation.ContainSensitiveWord": "短信包含敏感词，发送失败",
}


def _format_tencent_error(code: str, message: str) -> str:
    """将腾讯云底层错误转为对用户友好的中文提示"""
    # 1. 精确匹配错误码
    if code in TENCENT_SMS_ERROR_MAP:
        return TENCENT_SMS_ERROR_MAP[code]

    # 2. 模糊匹配消息内容中的风控关键字
    msg_lower = (message or '').lower()
    if 'exceeds the upper limit' in msg_lower or 'dailylimit' in msg_lower:
        return "今日该手机号获取验证码次数已达上限，请明天再试"
    if 'frequency' in msg_lower or 'thirtysecond' in msg_lower or 'onehour' in msg_lower:
        return "获取验证码过于频繁，请稍后再试"

    # 3. 兜底
    return "短信发送失败，请稍后重试"


class SmsService:
    def __init__(self):
        self.secret_id = Config.TENCENTCLOUD_SECRET_ID
        self.secret_key = Config.TENCENTCLOUD_SECRET_KEY
        self.sdk_app_id = str(Config.TENCENTCLOUD_SMS_SDK_APP_ID)
        self.sign_name = Config.TENCENTCLOUD_SMS_SIGN_NAME
        self.template_id = str(Config.TENCENTCLOUD_SMS_TEMPLATE_ID)
        self.region = Config.TENCENTCLOUD_SMS_REGION or 'ap-guangzhou'

    def _get_client(self):
        """懒加载获取腾讯云短信客户端"""
        if not self.secret_id or not self.secret_key:
            return None

        try:
            from tencentcloud.common import credential
            from tencentcloud.sms.v20210111 import sms_client

            cred = credential.Credential(self.secret_id, self.secret_key)
            client = sms_client.SmsClient(cred, self.region)
            return client
        except Exception as e:
            logger.error(f"[SmsService] 初始化腾讯云客户端失败: {e}")
            return None

    def send_code(self, phone: str) -> tuple[bool, str]:
        """
        发送验证码
        :param phone: 11位中国大陆手机号
        :return: (success: bool, msg: str)
        """
        now = time.time()
        # 1. 生成6位随机验证码（已移除频控提示，允许重新获取时直接覆盖生成最新验证码）
        code = f"{random.randint(100000, 999999)}"

        # 2. 检查是否处于本地 Mock 模式（未配置密钥）
        client = self._get_client()
        if not client or not self.sdk_app_id or not self.template_id:
            logger.warning(f"[SmsService-MOCK] 未配置腾讯云短信秘钥，使用模拟发送: 手机号={phone}, 验证码={code}")
            print(f"\n=======================================================")
            print(f"[DEBUG-SMS] 手机号: {phone} 模拟验证码: {code}")
            print(f"=======================================================\n")
            _SMS_CACHE[phone] = {
                'code': code,
                'expire_at': now + CODE_EXPIRE_SECONDS,
                'send_at': now
            }
            return True, "验证码已发送（本地模拟）"

        # 4. 调用腾讯云短信接口
        try:
            from tencentcloud.sms.v20210111 import models

            req = models.SendSmsRequest()
            req.SmsSdkAppId = self.sdk_app_id
            req.SignName = self.sign_name
            req.TemplateId = self.template_id

            # 国内手机号腾讯云要求格式为 +86XXXXXXXXXXX
            formatted_phone = f"+86{phone}" if not phone.startswith('+') else phone
            req.PhoneNumberSet = [formatted_phone]

            # 模板参数：变量值按模板占位符顺序传递。模板为仅含一个变量：验证码为：{1}，您正在登录...
            req.TemplateParamSet = [code]

            resp = client.SendSms(req)

            status_list = getattr(resp, 'SendStatusSet', [])
            if not status_list:
                logger.error(f"[SmsService] 腾讯云未返回发送状态: {resp.to_json_string()}")
                return False, "短信发送失败，服务响应异常"

            status = status_list[0]
            if status.Code == 'Ok':
                # 写入缓存
                _SMS_CACHE[phone] = {
                    'code': code,
                    'expire_at': now + CODE_EXPIRE_SECONDS,
                    'send_at': now
                }
                logger.info(f"[SmsService] 短信验证码已发送至 {phone}")
                return True, "验证码已发送"
            else:
                logger.error(f"[SmsService] 腾讯云发送短信失败: Code={status.Code}, Message={status.Message}")
                user_friendly_msg = _format_tencent_error(status.Code, status.Message)
                return False, user_friendly_msg

        except Exception as e:
            logger.exception(f"[SmsService] 调用腾讯云短信异常: {e}")
            err_str = str(e)
            user_friendly_msg = _format_tencent_error('', err_str)
            return False, user_friendly_msg

    def verify_code(self, phone: str, input_code: str) -> bool:
        """
        校验验证码
        :param phone: 手机号
        :param input_code: 用户输入的验证码
        :return: bool
        """
        clean_phone = str(phone or '').strip()
        clean_code = str(input_code or '').strip()

        if not clean_phone or not clean_code:
            logger.warning(f"[SmsService-VERIFY] 手机号或验证码为空: phone='{clean_phone}', code='{clean_code}'")
            return False

        record = _SMS_CACHE.get(clean_phone)
        if not record:
            logger.warning(f"[SmsService-VERIFY] 内存中未找到验证码记录(可能服务已重启或已过期销毁): phone='{clean_phone}', 当前所有缓存号码={list(_SMS_CACHE.keys())}")
            return False

        now = time.time()
        if now > record.get('expire_at', 0):
            logger.warning(f"[SmsService-VERIFY] 验证码已过期: phone='{clean_phone}', expire_at={record.get('expire_at')}, now={now}")
            _SMS_CACHE.pop(clean_phone, None)
            return False

        expected_code = str(record.get('code') or '').strip()
        if expected_code == clean_code:
            # 校验成功后立即清除验证码，防止复用
            _SMS_CACHE.pop(clean_phone, None)
            logger.info(f"[SmsService-VERIFY] 验证码核验成功: phone='{clean_phone}'")
            return True

        logger.warning(f"[SmsService-VERIFY] 验证码不匹配: phone='{clean_phone}', 输入='{clean_code}', 期望='{expected_code}'")
        return False


sms_service = SmsService()
