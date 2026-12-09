# backend/utils/sms_service.py
"""腾讯云短信发送服务封装。

验证码统一落库（sms_codes 表），而不是放在进程内存：
生产环境 gunicorn 4 worker，内存缓存会导致「A 进程发码、B 进程校验」必然失败。
"""
import hmac
import logging
import random
from datetime import datetime, timezone

from config import Config

logger = logging.getLogger(__name__)

# 验证码有效时长（秒）：5 分钟；发送间隔默认 60 秒（可由 Config 覆盖）
CODE_EXPIRE_SECONDS = 300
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
    if code in TENCENT_SMS_ERROR_MAP:
        return TENCENT_SMS_ERROR_MAP[code]

    msg_lower = (message or '').lower()
    if 'exceeds the upper limit' in msg_lower or 'dailylimit' in msg_lower:
        return "今日该手机号获取验证码次数已达上限，请明天再试"
    if 'frequency' in msg_lower or 'thirtysecond' in msg_lower or 'onehour' in msg_lower:
        return "获取验证码过于频繁，请稍后再试"
    return "短信发送失败，请稍后重试"


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _utc_ts():
    return datetime.now(timezone.utc).timestamp()


def _utc_from_ts(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).replace(tzinfo=None)


def _utc_to_ts(value):
    if value is None:
        return 0
    return value.replace(tzinfo=timezone.utc).timestamp()


class SmsService:
    def __init__(self):
        self.secret_id = Config.TENCENTCLOUD_SECRET_ID
        self.secret_key = Config.TENCENTCLOUD_SECRET_KEY
        self.sdk_app_id = str(Config.TENCENTCLOUD_SMS_SDK_APP_ID)
        self.sign_name = Config.TENCENTCLOUD_SMS_SIGN_NAME
        self.template_id = str(Config.TENCENTCLOUD_SMS_TEMPLATE_ID)
        self.region = Config.TENCENTCLOUD_SMS_REGION or 'ap-guangzhou'

    # ------------------------------------------------------------
    # 客户端
    # ------------------------------------------------------------

    def _get_client(self):
        """懒加载获取腾讯云短信客户端"""
        if not self.secret_id or not self.secret_key:
            return None
        try:
            from tencentcloud.common import credential
            from tencentcloud.sms.v20210111 import sms_client

            cred = credential.Credential(self.secret_id, self.secret_key)
            return sms_client.SmsClient(cred, self.region)
        except Exception as e:
            logger.error(f"[SmsService] 初始化腾讯云客户端失败: {e}")
            return None

    # ------------------------------------------------------------
    # 验证码存取（数据库）
    # ------------------------------------------------------------

    def _get_record(self, phone):
        from models import SmsCode

        return SmsCode.query.filter_by(phone=phone).first()

    def _check_send_allowed(self, phone, now):
        """发送前频控：60 秒间隔 + 单号每日次数上限。"""
        record = self._get_record(phone)
        if not record:
            return True, ''

        interval = Config.SMS_CODE_SEND_INTERVAL_SECONDS or SEND_INTERVAL_SECONDS
        if record.send_at:
            elapsed = now - _utc_to_ts(record.send_at)
            if elapsed < interval:
                wait = max(1, int(interval - elapsed))
                return False, f'获取验证码过于频繁，请 {wait} 秒后再试'

        today = _utc_now().strftime('%Y-%m-%d')
        if record.send_date == today and (record.send_count or 0) >= (Config.SMS_CODE_DAILY_LIMIT or 10):
            return False, '今日获取验证码次数已达上限，请明天再试'
        return True, ''

    def _save_code(self, phone, code, now):
        from models import SmsCode, db

        record = self._get_record(phone)
        today = _utc_now().strftime('%Y-%m-%d')
        if record is None:
            record = SmsCode(phone=phone)
            db.session.add(record)

        if record.send_date != today:
            record.send_date = today
            record.send_count = 0

        record.code = code
        record.expire_at = _utc_from_ts(now + CODE_EXPIRE_SECONDS)
        record.send_at = _utc_from_ts(now)
        record.attempts = 0
        record.send_count = (record.send_count or 0) + 1
        db.session.commit()

    def _clear_code(self, record):
        from models import db

        record.code = ''
        record.expire_at = None
        record.attempts = 0
        db.session.commit()

    # ------------------------------------------------------------
    # 对外接口
    # ------------------------------------------------------------

    def send_code(self, phone: str) -> tuple[bool, str]:
        """
        发送验证码
        :param phone: 11位中国大陆手机号
        :return: (success: bool, msg: str)
        """
        now = _utc_ts()

        allowed, reason = self._check_send_allowed(phone, now)
        if not allowed:
            return False, reason

        code = f"{random.randint(100000, 999999)}"

        # 本地 Mock 模式（未配置腾讯云密钥）
        client = self._get_client()
        if not client or not self.sdk_app_id or not self.template_id:
            logger.warning(f"[SmsService-MOCK] 未配置腾讯云短信秘钥，使用模拟发送: 手机号={phone}, 验证码={code}")
            print("\n=======================================================")
            print(f"[DEBUG-SMS] 手机号: {phone} 模拟验证码: {code}")
            print("=======================================================\n")
            self._save_code(phone, code, now)
            return True, "验证码已发送（本地模拟）"

        try:
            from tencentcloud.sms.v20210111 import models

            req = models.SendSmsRequest()
            req.SmsSdkAppId = self.sdk_app_id
            req.SignName = self.sign_name
            req.TemplateId = self.template_id

            # 国内手机号腾讯云要求格式为 +86XXXXXXXXXXX
            formatted_phone = f"+86{phone}" if not phone.startswith('+') else phone
            req.PhoneNumberSet = [formatted_phone]

            # 模板参数：变量值按模板占位符顺序传递
            req.TemplateParamSet = [code]

            resp = client.SendSms(req)

            status_list = getattr(resp, 'SendStatusSet', [])
            if not status_list:
                logger.error(f"[SmsService] 腾讯云未返回发送状态: {resp.to_json_string()}")
                return False, "短信发送失败，服务响应异常"

            status = status_list[0]
            if status.Code == 'Ok':
                self._save_code(phone, code, now)
                logger.info(f"[SmsService] 短信验证码已发送至 {phone}")
                return True, "验证码已发送"

            logger.error(f"[SmsService] 腾讯云发送短信失败: Code={status.Code}, Message={status.Message}")
            return False, _format_tencent_error(status.Code, status.Message)

        except Exception as e:
            logger.exception(f"[SmsService] 调用腾讯云短信异常: {e}")
            return False, _format_tencent_error('', str(e))

    def verify_code(self, phone: str, input_code: str) -> bool:
        """
        校验验证码：有效期 + 错误次数上限，成功或失败超限后立即作废。
        """
        clean_phone = str(phone or '').strip()
        clean_code = str(input_code or '').strip()

        if not clean_phone or not clean_code:
            return False

        record = self._get_record(clean_phone)
        if not record or not record.code:
            logger.warning(f"[SmsService-VERIFY] 无可用验证码: phone='{clean_phone}'")
            return False

        if record.expire_at is None or _utc_now() > record.expire_at:
            logger.warning(f"[SmsService-VERIFY] 验证码已过期: phone='{clean_phone}'")
            self._clear_code(record)
            return False

        max_attempts = Config.SMS_CODE_MAX_ATTEMPTS or 5
        if (record.attempts or 0) >= max_attempts:
            self._clear_code(record)
            return False

        expected = str(record.code or '')
        if hmac.compare_digest(expected, clean_code):
            # 校验成功立即作废，防止复用
            self._clear_code(record)
            logger.info(f"[SmsService-VERIFY] 验证码核验成功: phone='{clean_phone}'")
            return True

        record.attempts = (record.attempts or 0) + 1
        if record.attempts >= max_attempts:
            # 达到错误上限，直接作废该验证码
            record.code = ''
            record.expire_at = None
        from models import db

        db.session.commit()
        logger.warning(f"[SmsService-VERIFY] 验证码不匹配: phone='{clean_phone}'，已错误 {record.attempts} 次")
        return False


sms_service = SmsService()
