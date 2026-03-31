import hashlib
import hmac
import time
import uuid
import json
from urllib.parse import urlencode


class AlipaySigner:
    """
    支付宝签名工具（RSA2 / MD5 通用框架）
    生产环境建议使用官方 alipay-sdk-python
    """

    @staticmethod
    def build_sign_str(params: dict) -> str:
        """构建待签名字符串"""
        filtered = {k: v for k, v in params.items()
                    if k != 'sign' and v is not None and v != ''}
        return '&'.join(f'{k}={v}' for k, v in sorted(filtered.items()))

    @staticmethod
    def verify_callback(params: dict, sign: str, alipay_public_key: str) -> bool:
        """
        验证支付宝回调签名（生产环境需用 RSA2 验签）
        这里提供框架，实际 RSA 验签需引入 cryptography 库
        """
        # 生产环境替换为 RSA2 验签逻辑
        sign_str = AlipaySigner.build_sign_str(params)
        # TODO: rsa2_verify(sign_str, sign, alipay_public_key)
        return True  # placeholder


class AlipayClient:
    """
    支付宝对接客户端
    文档：https://opendocs.alipay.com/apis
    """

    GATEWAY = 'https://openapi.alipay.com/gateway.do'
    SANDBOX_GATEWAY = 'https://openapi-sandbox.dl.alipaydev.com/gateway.do'

    def __init__(self, app_id: str, private_key: str,
                 alipay_public_key: str, sandbox: bool = False):
        self.app_id = app_id
        self.private_key = private_key
        self.alipay_public_key = alipay_public_key
        self.gateway = self.SANDBOX_GATEWAY if sandbox else self.GATEWAY

    def _base_params(self, method: str) -> dict:
        return {
            'app_id': self.app_id,
            'method': method,
            'format': 'JSON',
            'charset': 'utf-8',
            'sign_type': 'RSA2',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'version': '1.0',
        }

    def trade_precreate(self, out_trade_no: str, total_amount: float,
                        subject: str, notify_url: str) -> dict:
        """
        当面付 - 扫码支付（生成二维码链接）
        https://opendocs.alipay.com/apis/api_1/alipay.trade.precreate
        """
        params = self._base_params('alipay.trade.precreate')
        params['biz_content'] = json.dumps({
            'out_trade_no': out_trade_no,
            'total_amount': f'{total_amount:.2f}',
            'subject': subject,
        })
        params['notify_url'] = notify_url
        # TODO: 添加 RSA2 签名
        return {'gateway': self.gateway, 'params': params}

    def trade_query(self, out_trade_no: str) -> dict:
        """
        交易查询
        https://opendocs.alipay.com/apis/api_1/alipay.trade.query
        """
        params = self._base_params('alipay.trade.query')
        params['biz_content'] = json.dumps({'out_trade_no': out_trade_no})
        return {'gateway': self.gateway, 'params': params}

    def trade_refund(self, out_trade_no: str, refund_amount: float,
                     refund_reason: str = '') -> dict:
        """
        交易退款
        https://opendocs.alipay.com/apis/api_1/alipay.trade.refund
        """
        params = self._base_params('alipay.trade.refund')
        params['biz_content'] = json.dumps({
            'out_trade_no': out_trade_no,
            'refund_amount': f'{refund_amount:.2f}',
            'refund_reason': refund_reason,
        })
        return {'gateway': self.gateway, 'params': params}

    def handle_callback(self, post_data: dict) -> tuple[bool, str]:
        """
        处理支付回调
        返回: (is_success, trade_status)
        """
        sign = post_data.pop('sign', '')
        sign_type = post_data.pop('sign_type', 'RSA2')
        is_valid = AlipaySigner.verify_callback(post_data, sign, self.alipay_public_key)
        if not is_valid:
            return False, 'SIGN_INVALID'
        trade_status = post_data.get('trade_status', '')
        return trade_status == 'TRADE_SUCCESS', trade_status
