import urllib.request
import json

def api_call(url, data=None, headers=None, method='POST'):
    req_headers = {'Content-Type': 'application/json'}
    if headers:
        req_headers.update(headers)
    
    if data is not None:
        req = urllib.request.Request(
            url, 
            data=json.dumps(data).encode('utf-8'),
            headers=req_headers,
            method=method
        )
    else:
        req = urllib.request.Request(url, headers=req_headers, method=method)
    
    with urllib.request.urlopen(req, timeout=10) as response:
        return response.status, response.read().decode('utf-8')

base_url = 'http://localhost:5000'

print('=' * 60)
print('详细 API 测试')
print('=' * 60)

# 1. 测试首页
print('\n[1] 测试首页 GET /')
try:
    status, body = api_call(f'{base_url}/', method='GET')
    print(f'  状态码: {status}')
    data = json.loads(body)
    print(f'  系统名称: {data.get("name")}')
    print(f'  版本: {data.get("version")}')
except Exception as e:
    print(f'  错误: {e}')

# 2. 测试商品列表
print('\n[2] 测试商品列表 POST /api/v1/products')
try:
    status, body = api_call(f'{base_url}/api/v1/products', data={})
    print(f'  状态码: {status}')
    print(f'  原始响应: {body[:500]}...')
    data = json.loads(body)
    print(f'  errcode: {data.get("errcode")}')
    print(f'  errmsg: {data.get("errmsg")}')
    result_data = data.get('data', {})
    print(f'  data 类型: {type(result_data)}')
    print(f'  data keys: {list(result_data.keys()) if isinstance(result_data, dict) else "N/A"}')
    if isinstance(result_data, dict):
        products = result_data.get('products', [])
        print(f'  products 数量: {len(products)}')
        for p in products[:2]:
            print(f'    - {p.get("name")}')
except Exception as e:
    import traceback
    print(f'  错误: {e}')
    traceback.print_exc()

# 3. 测试会员等级配置
print('\n[3] 测试会员等级配置 POST /api/v1/levels')
try:
    status, body = api_call(f'{base_url}/api/v1/levels', data={})
    print(f'  状态码: {status}')
    print(f'  原始响应: {body[:500]}...')
    data = json.loads(body)
    print(f'  errcode: {data.get("errcode")}')
    print(f'  errmsg: {data.get("errmsg")}')
    result_data = data.get('data', {})
    if isinstance(result_data, dict):
        levels = result_data.get('levels', [])
        print(f'  levels 数量: {len(levels)}')
        for level in levels[:2]:
            print(f'    - {level.get("level_name")}')
except Exception as e:
    import traceback
    print(f'  错误: {e}')
    traceback.print_exc()

print('\n' + '=' * 60)
print('测试完成')
print('=' * 60)
