import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 60)
print('使用 Flask 测试客户端测试')
print('=' * 60)

from application import app

print(f'\n应用名称: {app.name}')
print(f'应用对象: {app}')

print('\n[1] 检查路由...')
for rule in app.url_map.iter_rules():
    if rule.rule == '/' or rule.rule == '/api/info':
        print(f'  {rule.rule}: {rule.methods}')
        endpoint = rule.endpoint
        view_func = app.view_functions.get(endpoint)
        if view_func:
            import inspect
            source = inspect.getsource(view_func)
            print(f'    视图函数:')
            for line in source.split('\n')[:10]:
                print(f'      {line}')

print('\n[2] 使用测试客户端请求...')
with app.test_client() as client:
    print('  请求 GET / ...')
    response = client.get('/')
    print(f'  状态码: {response.status_code}')
    print(f'  Content-Type: {response.content_type}')
    print(f'  响应长度: {len(response.data)} 字节')
    
    if 'text/html' in response.content_type:
        print(f'\n  ✓ 响应是 HTML 格式！')
        print(f'  前 500 字符:')
        print('  ' + '-' * 50)
        text = response.data.decode('utf-8')
        print(f'  {text[:500]}')
    elif 'application/json' in response.content_type:
        import json
        data = json.loads(response.data)
        print(f'\n  ✗ 响应是 JSON 格式！')
        print(f'  内容: {str(data)[:500]}...')

print('\n[3] 请求 GET /api/info ...')
with app.test_client() as client:
    response = client.get('/api/info')
    print(f'  状态码: {response.status_code}')
    print(f'  Content-Type: {response.content_type}')

print('\n' + '=' * 60)
print('测试完成')
print('=' * 60)
