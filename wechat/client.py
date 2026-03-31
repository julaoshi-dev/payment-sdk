import hashlib
import hmac
import json
import time
import uuid
import base64
import requests
from typing import Optional


class WechatPaySigner:
    """
    微信支付 v3 签名工具
    文档：https://pay.weixin.qq.com/wiki/doc/apiv3/wechatpay/wechatpay4_0.shtml
    """

    @staticmethod
    def build_sign_str(method: str, url: str, timestamp: str,
                       nonce_str: str, body: str) -> str:
        return f'{method}\n{url}\n{timestamp}\n{nonce_str}\n{body}\n'

    @staticmethod
    def gen_nonce_str() -> str:
        return uuid.uuid4().hex

    @staticmethod
    def verify_callback(headers: dict, body: str, wechat_public_key: str) -> bool:
        """
        验证微信支付回调签名
        生产环境需引入 cryptography 库做 RSA-SHA256 验签
        """
        # TODO: 实现 RSA-SHA256 验签
        # timestamp = headers.get('Wechatpay-Timestamp')
        # nonce = headers.get('Wechatpay-Nonce')
        # signature = headers.get('Wechatpay-Signature')
        return True  # placeholder


class WechatPayClient:
    """
    微信支付 v3 对接客户端
    文档：https://pay.weixin.qq.com/wiki/doc/apiv3/apis/index.shtml
    """

    BASE_URL = 'https://api.mch.weixin.qq.com'

    def __init__(self, mch_id: str, private_key: str,
                 serial_no: str, api_v3_key: str, app_id: str):
        self.mch_id = mch_id
        self.private_key = private_key
        self.serial_no = serial_no
        self.api_v3_key = api_v3_key
        self.app_id = app_id

    def _auth_header(self, method: str, url: str, body: str) -> str:
        timestamp = str(int(time.time()))
        nonce_str = WechatPaySigner.gen_nonce_str()
        sign_str = WechatPaySigner.build_sign_str(method, url, timestamp, nonce_str, body)
        # TODO: RSA-SHA256 签名 sign_str 用 private_key
        signature = 'YOUR_SIGNATURE'  # placeholder
        return (f'WECHATPAY2-SHA256-RSA2048 mchid="{self.mch_id}",'
                f'nonce_str="{nonce_str}",signature="{signature}",'
                f'timestamp="{timestamp}",serial_no="{self.serial_no}"')

    def native_pay(self, out_trade_no: str, total: int,
                   description: str, notify_url: str) -> dict:
        """
        Native 支付（PC 扫码）
        total 单位：分
        https://pay.weixin.qq.com/wiki/doc/apiv3/apis/chapter3_4_1.shtml
        """
        url = '/v3/pay/transactions/native'
        body = json.dumps({
            'appid': self.app_id,
            'mchid': self.mch_id,
            'description': description,
            'out_trade_no': out_trade_no,
            'notify_url': notify_url,
            'amount': {'total': total, 'currency': 'CNY'},
        })
        return {'url': self.BASE_URL + url, 'body': body,
                'auth': self._auth_header('POST', url, body)}

    def jsapi_pay(self, out_trade_no: str, total: int,
                  description: str, notify_url: str, openid: str) -> dict:
        """
        JSAPI 支付（公众号/小程序）
        https://pay.weixin.qq.com/wiki/doc/apiv3/apis/chapter3_1_1.shtml
        """
        url = '/v3/pay/transactions/jsapi'
        body = json.dumps({
            'appid': self.app_id,
            'mchid': self.mch_id,
            'description': description,
            'out_trade_no': out_trade_no,
            'notify_url': notify_url,
            'amount': {'total': total, 'currency': 'CNY'},
            'payer': {'openid': openid},
        })
        return {'url': self.BASE_URL + url, 'body': body,
                'auth': self._auth_header('POST', url, body)}

    def query_order(self, out_trade_no: str) -> dict:
        """
        查询订单
        https://pay.weixin.qq.com/wiki/doc/apiv3/apis/chapter3_4_2.shtml
        """
        url = f'/v3/pay/transactions/out-trade-no/{out_trade_no}?mchid={self.mch_id}'
        return {'url': self.BASE_URL + url,
                'auth': self._auth_header('GET', url, '')}

    def refund(self, out_trade_no: str, out_refund_no: str,
               total: int, refund: int, reason: str = '') -> dict:
        """
        申请退款
        https://pay.weixin.qq.com/wiki/doc/apiv3/apis/chapter3_4_9.shtml
        """
        url = '/v3/refund/domestic/refunds'
        body = json.dumps({
            'out_trade_no': out_trade_no,
            'out_refund_no': out_refund_no,
            'reason': reason,
            'amount': {'refund': refund, 'total': total, 'currency': 'CNY'},
        })
        return {'url': self.BASE_URL + url, 'body': body,
                'auth': self._auth_header('POST', url, body)}

    def handle_callback(self, headers: dict, body: str) -> tuple[bool, dict]:
        """
        处理微信支付回调
        返回: (is_valid, decrypted_data)
        """
        is_valid = WechatPaySigner.verify_callback(headers, body, '')
        if not is_valid:
            return False, {}
        data = json.loads(body)
        # TODO: 解密 resource.ciphertext
        return True, data
