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
        return response.status, json.loads(response.read().decode('utf-8'))

base_url = 'http://localhost:5000'

print('=' * 60)
print('VIP 会员系统测试')
print('=' * 60)

# 1. 测试首页
print('\n[1] 测试首页 GET /')
try:
    status, data = api_call(f'{base_url}/', method='GET')
    print(f'  状态码: {status}')
    print(f'  系统名称: {data.get("name")}')
    print(f'  版本: {data.get("version")}')
    print(f'  描述: {data.get("description")}')
    print(f'  API 数量: {len(data.get("apis", {}))}')
except Exception as e:
    print(f'  错误: {e}')

# 2. 测试商品列表
print('\n[2] 测试商品列表 POST /api/v1/products')
try:
    status, data = api_call(f'{base_url}/api/v1/products', {})
    print(f'  状态码: {status}')
    products = data.get('data', {}).get('products', [])
    categories = data.get('data', {}).get('categories', [])
    print(f'  商品数量: {len(products)}')
    print(f'  商品分类: {categories}')
    if products:
        for p in products[:3]:
            print(f'    - {p.get("name")}: {p.get("category")} - {p.get("price")}')
except Exception as e:
    print(f'  错误: {e}')

# 3. 测试会员等级配置
print('\n[3] 测试会员等级配置 POST /api/v1/levels')
try:
    status, data = api_call(f'{base_url}/api/v1/levels', {})
    print(f'  状态码: {status}')
    levels = data.get('data', {}).get('levels', [])
    level_order = data.get('data', {}).get('level_order', [])
    print(f'  等级数量: {len(levels)}')
    print(f'  等级顺序: {level_order}')
    for level in levels:
        req = level.get('requirements', {})
        print(f'    - {level.get("level_name")}: 积分>={req.get("min_points")}, 消费>={req.get("min_spent")}, 折扣{level.get("discount_rate")}')
except Exception as e:
    print(f'  错误: {e}')

# 4. 测试注册
print('\n[4] 测试注册 POST /api/v1/register')
try:
    status, data = api_call(f'{base_url}/api/v1/register', {
        'username': 'test_user_001',
        'password': '123456'
    })
    print(f'  状态码: {status}')
    print(f'  结果: {data}')
except Exception as e:
    print(f'  错误: {e}')

# 5. 测试登录
print('\n[5] 测试登录 POST /api/v1/login')
try:
    status, data = api_call(f'{base_url}/api/v1/login', {
        'username': 'test_user_001',
        'password': '123456'
    })
    print(f'  状态码: {status}')
    print(f'  errcode: {data.get("errcode")}')
    token = data.get('data', {}).get('token')
    user_info = data.get('data', {}).get('user_info', {})
    if token:
        print(f'  Token 已获取')
    if user_info:
        print(f'  用户ID: {user_info.get("id")}')
        print(f'  用户名: {user_info.get("username")}')
        print(f'  会员等级: {user_info.get("level")}')
        print(f'  当前积分: {user_info.get("total_points")}')
except Exception as e:
    print(f'  错误: {e}')

print('\n' + '=' * 60)
print('测试完成！')
print('=' * 60)
