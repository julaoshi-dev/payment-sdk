# examples: 支付宝对接示例
from alipay.client import AlipayClient

# 初始化客户端（沙盒模式）
client = AlipayClient(
    app_id='2021000122671841',  # 替换为你的 AppID
    private_key='YOUR_PRIVATE_KEY',
    alipay_public_key='ALIPAY_PUBLIC_KEY',
    sandbox=True
)

# 1. 发起扫码支付
print('=== 扫码支付 ===')
result = client.trade_precreate(
    out_trade_no='ORDER20260331001',
    total_amount=0.01,
    subject='测试商品',
    notify_url='https://your.domain/callback/alipay'
)
print(result)

# 2. 查询订单
print('=== 查询订单 ===')
result = client.trade_query(out_trade_no='ORDER20260331001')
print(result)

# 3. 申请退款
print('=== 申请退款 ===')
result = client.trade_refund(
    out_trade_no='ORDER20260331001',
    refund_amount=0.01,
    refund_reason='用户申请退款'
)
print(result)

# 4. 处理回调（模拟）
print('=== 处理回调 ===')
callback_data = {
    'out_trade_no': 'ORDER20260331001',
    'trade_status': 'TRADE_SUCCESS',
    'total_amount': '0.01',
    'sign': 'mock_sign',
    'sign_type': 'RSA2'
}
is_success, status = client.handle_callback(callback_data)
print(f'回调处理结果: {is_success}, 状态: {status}')
