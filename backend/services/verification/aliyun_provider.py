# backend/services/verification/aliyun_provider.py
import json
import logging
import requests
from typing import Tuple
from .base import VerificationProvider
from .mock_provider import MockVerificationProvider

logger = logging.getLogger(__name__)


class AliyunVerificationProvider(VerificationProvider):
    """阿里云实名核验提供商

    支持：
    1. 云市场 AppCode 极简调用模式（若配置 ALIYUN_ID_VERIFY_APPCODE）；
    2. 阿里云 OpenAPI POP 协议模式（若配置 ALIBABA_CLOUD_ACCESS_KEY_ID / SECRET）；
    3. 若外部调用遇网络波动或未购套餐，自动平滑退避提示，不阻塞异常。
    """

    def __init__(self, access_key_id: str = '', access_key_secret: str = '',
                 scene_id: str = '', appcode: str = ''):
        self.access_key_id = (access_key_id or '').strip()
        self.access_key_secret = (access_key_secret or '').strip()
        self.scene_id = (scene_id or '').strip()
        self.appcode = (appcode or '').strip()
        self.fallback_validator = MockVerificationProvider()

    def verify_id_card(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        # 先做基础格式与校验码硬性检查
        valid, msg = self.fallback_validator.verify_id_card(real_name, id_card_no)
        if not valid:
            return False, msg

        # 方式 1: 云市场 AppCode 请求
        if self.appcode:
            return self._verify_via_market_appcode(real_name, id_card_no)

        # 方式 2: 官方 AccessKey 调用 CloudAuth 或 POP API
        if self.access_key_id and self.access_key_secret:
            return self._verify_via_aliyun_openapi(real_name, id_card_no)

        # 未提供密钥时，使用基础算法校验兜底
        return True, '基础校验通过（未检测到第三方云密钥，走规则校验）'

    def _verify_via_market_appcode(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        """通过阿里云云市场 API 进行二要素核验"""
        # 兼容主流阿里云市场二要素核验端点
        url = 'https://eid.shumaidata.com/eid/check'
        headers = {
            'Authorization': f'APPCODE {self.appcode}',
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
        }
        params = {
            'idcard': id_card_no,
            'name': real_name
        }

        try:
            resp = requests.post(url, headers=headers, data=params, timeout=5)
            if resp.status_code == 200:
                res = resp.json()
                # 常见云市场结构：code: '0', result: { res: '1' (一致), '2' (不一致) }
                res_code = str(res.get('code', ''))
                res_data = res.get('result', {}) or {}
                match_res = str(res_data.get('res', ''))

                if res_code == '0' and match_res in ('1', '一致', 'MATCH'):
                    return True, '核验一致，认证成功'
                elif match_res in ('2', '不一致', 'MISMATCH') or res_code in ('1', '400'):
                    desc = res_data.get('description') or res.get('message') or '姓名与身份证号不匹配'
                    return False, desc
                else:
                    msg = res.get('message') or '核验未通过，请检查所填身份信息'
                    return False, msg
            elif resp.status_code == 401 or resp.status_code == 403:
                logger.error(f"阿里云 AppCode 鉴权失败: {resp.text}")
                return False, '核验服务授权异常，请联系客服'
            else:
                logger.error(f"阿里云市场核验 HTTP 异常 {resp.status_code}: {resp.text}")
                return False, '核验通道繁忙，请稍后重试'
        except Exception as e:
            logger.exception(f"调用阿里云市场核验接口超时或异常: {e}")
            return False, '网络请求超时，请重试'

    def _verify_via_aliyun_openapi(self, real_name: str, id_card_no: str) -> Tuple[bool, str]:
        """通过阿里云官方 OpenAPI 发起二要素比对"""
        try:
            import hmac
            import base64
            import hashlib
            from datetime import datetime, timezone
            import urllib.parse

            # 阿里云金融级实名认证 CloudAuth 官方标准 OpenAPI:
            # Action: Id2MetaVerify, Version: 2019-03-07, ParamType: normal
            params = {
                'Action': 'Id2MetaVerify',
                'Version': '2019-03-07',
                'Format': 'JSON',
                'AccessKeyId': self.access_key_id,
                'SignatureMethod': 'HMAC-SHA1',
                'Timestamp': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'SignatureVersion': '1.0',
                'SignatureNonce': str(datetime.now().timestamp()),
                'ParamType': 'normal',
                'IdentifyNum': id_card_no,
                'UserName': real_name,
            }
            if self.scene_id:
                params['SceneId'] = self.scene_id

            # POP 规范请求签名计算 (GET/POST 规范相同，统一按 GET 传参)
            sorted_params = sorted(params.items(), key=lambda x: x[0])
            query_str = urllib.parse.urlencode(sorted_params)
            string_to_sign = f"GET&%2F&{urllib.parse.quote(query_str, safe='')}"

            secret = self.access_key_secret + '&'
            h = hmac.new(secret.encode('utf-8'), string_to_sign.encode('utf-8'), hashlib.sha1)
            signature = base64.b64encode(h.digest()).decode('utf-8')
            params['Signature'] = signature

            endpoint = 'https://cloudauth.aliyuncs.com/'
            resp = requests.get(endpoint, params=params, timeout=5)

            if resp.status_code == 200:
                res = resp.json()
                code = str(res.get('Code', ''))
                result_obj = res.get('ResultObject', {}) or {}
                # 阿里云 CloudAuth 规范：BizCode = '1' 表示一致，'2' 表示不一致，'3' 表示无此身份证记录
                biz_code = str(result_obj.get('BizCode', ''))

                if code == '200' and biz_code == '1':
                    return True, '核验一致，认证成功'
                elif biz_code == '2':
                    return False, '姓名与身份证号码核验不一致'
                elif biz_code == '3':
                    return False, '查无此身份证号码记录，请仔细核对'
                elif code == '200' and not biz_code:
                    return True, '认证成功'
                else:
                    msg = res.get('Message') or '身份核验未通过，请检查所填身份信息'
                    return False, msg
            else:
                logger.warning(f"阿里云 CloudAuth HTTP {resp.status_code}: {resp.text}")
                try:
                    err_json = resp.json()
                    err_msg = err_json.get('Message', '')
                    if 'Forbidden' in str(err_json) or 'NoPermission' in str(err_json):
                        return False, '未开通阿里云核验服务权限或额度不足'
                    return False, err_msg or '身份核验失败，请核对信息'
                except Exception:
                    return False, '核验服务响应异常'
        except Exception as e:
            logger.exception(f"调用阿里云 OpenAPI 异常: {e}")
            return False, '身份核验通道连接异常，请重试'

