# examples: 微信支付对接示例
from wechat.client import WechatPayClient

# 初始化客户端
client = WechatPayClient(
    mch_id='1234567890',       # 替换为你的商户号
    private_key='YOUR_PRIVATE_KEY',
    serial_no='YOUR_SERIAL_NO',
    api_v3_key='YOUR_API_V3_KEY',
    app_id='wx1234567890abcdef'
)

# 1. Native 扫码支付
print('=== Native 扫码支付 ===')
result = client.native_pay(
    out_trade_no='ORDER20260331001',
    total=1,  # 单位：分
    description='测试商品',
    notify_url='https://your.domain/callback/wechat'
)
print(result)

# 2. JSAPI 支付（公众号/小程序）
print('=== JSAPI 支付 ===')
result = client.jsapi_pay(
    out_trade_no='ORDER20260331002',
    total=1,
    description='测试商品',
    notify_url='https://your.domain/callback/wechat',
    openid='oUpF8uMuAJO_M2pxb1Q9zNjWeS6o'
)
print(result)

# 3. 查询订单
print('=== 查询订单 ===')
result = client.query_order(out_trade_no='ORDER20260331001')
print(result)

# 4. 申请退款
print('=== 申请退款 ===')
result = client.refund(
    out_trade_no='ORDER20260331001',
    out_refund_no='REFUND20260331001',
    total=1,
    refund=1,
    reason='用户申请退款'
)
print(result)

# 5. 处理回调（模拟）
print('=== 处理回调 ===')
mock_headers = {
    'Wechatpay-Timestamp': '1774839881',
    'Wechatpay-Nonce': 'abc123',
    'Wechatpay-Signature': 'mock_signature'
}
mock_body = '{"id":"mock","resource":{"ciphertext":"mock"}}'
is_valid, data = client.handle_callback(mock_headers, mock_body)
print(f'回调验签结果: {is_valid}')
