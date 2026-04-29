import urllib.request
import json

def api_call(url, data=None, headers=None, method='POST'):
    req_headers = {'Content-Type': 'application/json'}
    if headers:
        req_headers.update(headers)
    
    if data:
        req = urllib.request.Request(
            url, 
            data=json.dumps(data).encode('utf-8'),
            headers=req_headers,
            method=method
        )
    else:
        req = urllib.request.Request(url, headers=req_headers, method=method)
    
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode('utf-8'))

base_url = 'http://localhost:5000'

print('=' * 50)
print('VIP 会员系统 API 测试')
print('=' * 50)

# 1. 测试首页
print('\n[1] 测试首页 GET /')
try:
    result = api_call(f'{base_url}/', method='GET')
    print(f"  系统名称: {result.get('name')}")
    print(f"  版本: {result.get('version')}")
    print(f"  API 数量: {len(result.get('apis', {}))}")
except Exception as e:
    print(f"  错误: {e}")

# 2. 测试注册
print('\n[2] 测试注册 POST /api/v1/register')
try:
    result = api_call(f'{base_url}/api/v1/register', {
        'username': 'demo_user',
        'password': '123456'
    })
    print(f"  结果: {result}")
except Exception as e:
    print(f"  (可能已注册) 错误: {e}")

# 3. 测试登录
print('\n[3] 测试登录 POST /api/v1/login')
result = api_call(f'{base_url}/api/v1/login', {
    'username': 'demo_user',
    'password': '123456'
})
print(f"  登录结果: {result.get('errcode')}")
token = result.get('data', {}).get('token')
if token:
    print(f"  Token: {token[:30]}...")

# 4. 测试商品列表
print('\n[4] 测试商品列表 POST /api/v1/products')
result = api_call(f'{base_url}/api/v1/products', {})
products = result.get('data', {}).get('products', [])
categories = result.get('data', {}).get('categories', [])
print(f"  商品数量: {len(products)}")
print(f"  商品分类: {categories}")
if products:
    print(f"  第一个商品: {products[0].get('name')} - {products[0].get('price')}")

# 5. 测试会员等级配置
print('\n[5] 测试会员等级配置 POST /api/v1/levels')
result = api_call(f'{base_url}/api/v1/levels', {})
levels = result.get('data', {}).get('levels', [])
print(f"  等级数量: {len(levels)}")
for level in levels:
    req = level.get('requirements', {})
    print(f"    - {level.get('level_name')}: 积分>={req.get('min_points')}, 消费>={req.get('min_spent')}, 折扣{level.get('discount_rate')}")

# 6. 测试获取用户信息
if token:
    print('\n[6] 测试用户信息 POST /api/v1/user/info')
    result = api_call(f'{base_url}/api/v1/user/info', {}, headers={'HTTP-X-TOKEN': token})
    user_info = result.get('data', {})
    print(f"  用户ID: {user_info.get('id')}")
    print(f"  用户名: {user_info.get('username')}")
    print(f"  会员等级: {user_info.get('level')} ({user_info.get('level_info', {}).get('level_name')})")
    print(f"  当前积分: {user_info.get('total_points')}")
    print(f"  总消费: {user_info.get('total_spent')}")

# 7. 测试签到
if token:
    print('\n[7] 测试签到 POST /api/v1/user/signin')
    result = api_call(f'{base_url}/api/v1/user/signin', {}, headers={'HTTP-X-TOKEN': token})
    print(f"  签到结果: {result}")
    data = result.get('data', {})
    print(f"  获得积分: {data.get('points_earned')}")
    print(f"  当前积分: {data.get('current_points')}")
    print(f"  当前等级: {data.get('level_name')}")

# 8. 测试积分明细
if token:
    print('\n[8] 测试积分明细 POST /api/v1/user/points')
    result = api_call(f'{base_url}/api/v1/user/points', {'limit': 5}, headers={'HTTP-X-TOKEN': token})
    summary = result.get('data', {}).get('summary', {})
    records = result.get('data', {}).get('records', [])
    print(f"  总获得积分: {summary.get('total_earned')}")
    print(f"  总消费积分: {summary.get('total_spent')}")
    print(f"  当前积分: {summary.get('current_points')}")
    print(f"  积分记录数: {len(records)}")

# 9. 测试购买商品
if token and products:
    print('\n[9] 测试购买商品 POST /api/v1/product/purchase')
    product = products[0]
    result = api_call(f'{base_url}/api/v1/product/purchase', {
        'product_id': product['id'],
        'quantity': 2
    }, headers={'HTTP-X-TOKEN': token})
    print(f"  购买结果: {result.get('errcode')}")
    data = result.get('data', {})
    print(f"  购买商品: {product.get('name')} x 2")
    print(f"  获得积分: {data.get('points_earned')}")
    print(f"  当前积分: {data.get('current_points')}")
    print(f"  总消费: {data.get('total_spent')}")
    print(f"  会员等级: {data.get('level_name')}")

# 10. 测试推荐商品
if token:
    print('\n[10] 测试推荐商品 POST /api/v1/user/recommendations')
    result = api_call(f'{base_url}/api/v1/user/recommendations', {'limit': 5}, headers={'HTTP-X-TOKEN': token})
    recommendations = result.get('data', {}).get('recommendations', [])
    stats = result.get('data', {}).get('stats', {})
    print(f"  推荐商品数: {len(recommendations)}")
    for i, rec in enumerate(recommendations[:3]):
        print(f"    {i+1}. {rec.get('name')} - {rec.get('price')} ({rec.get('recommendation_reason')})")

print('\n' + '=' * 50)
print('测试完成！')
print('=' * 50)
