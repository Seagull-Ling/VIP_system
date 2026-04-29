import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 60)
print('诊断应用配置')
print('=' * 60)

from application import create_app, app

print(f'\n[1] 应用对象: {app}')
print(f'    应用名称: {app.name}')

print(f'\n[2] 路由列表:')
for rule in app.url_map.iter_rules():
    print(f'    {rule}')

print(f'\n[3] 检查 "/" 路由:')
for rule in app.url_map.iter_rules():
    if rule.rule == '/':
        print(f'    找到路由: {rule}')
        print(f'    方法: {list(rule.methods)}')
        
        endpoint = rule.endpoint
        view_func = app.view_functions.get(endpoint)
        if view_func:
            import inspect
            source = inspect.getsource(view_func)
            print(f'    视图函数源码:')
            print('    ' + '-' * 50)
            for line in source.split('\n')[:15]:
                print(f'    {line}')
            print('    ' + '-' * 50)

print(f'\n[4] 测试 web 目录路径:')
web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web')
print(f'    web 目录: {web_dir}')
print(f'    目录存在: {os.path.exists(web_dir)}')
if os.path.exists(web_dir):
    print(f'    目录内容: {os.listdir(web_dir)}')

print(f'\n[5] 测试 send_from_directory:')
from flask import Flask, send_from_directory
test_app = Flask('test')

@test_app.route('/test')
def test_index():
    return send_from_directory(web_dir, 'index.html')

print(f'    测试路由已创建')

print(f'\n[6] 检查 index.html 内容:')
index_path = os.path.join(web_dir, 'index.html')
if os.path.exists(index_path):
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()
        print(f'    文件大小: {len(content)} 字节')
        print(f'    前 200 字符:')
        print(f'    {content[:200]}')
else:
    print(f'    文件不存在: {index_path}')

print('\n' + '=' * 60)
print('诊断完成')
print('=' * 60)
