import os
import sys

print('=' * 60)
print('启动 VIP 会员管理系统')
print('=' * 60)

print(f'\nPython 版本: {sys.version}')
print(f'当前目录: {os.getcwd()}')
print(f'sys.path[0]: {sys.path[0]}')

print('\n[1] 检查 application.py 路径...')
app_path = os.path.join(os.getcwd(), 'application.py')
print(f'    application.py 存在: {os.path.exists(app_path)}')

print('\n[2] 检查 web/index.html 路径...')
web_dir = os.path.join(os.getcwd(), 'web')
index_path = os.path.join(web_dir, 'index.html')
print(f'    web 目录存在: {os.path.exists(web_dir)}')
print(f'    index.html 存在: {os.path.exists(index_path)}')
if os.path.exists(index_path):
    print(f'    index.html 大小: {os.path.getsize(index_path)} 字节')

print('\n[3] 导入 application 模块...')
from application import app, create_app

print(f'    应用名称: {app.name}')
print(f'    应用对象: {app}')

print('\n[4] 检查路由...')
for rule in app.url_map.iter_rules():
    if rule.rule == '/':
        print(f'    找到 "/" 路由: {rule}')
        endpoint = rule.endpoint
        view_func = app.view_functions.get(endpoint)
        if view_func:
            import inspect
            source = inspect.getsource(view_func)
            print(f'    视图函数源码:')
            print('    ' + '-' * 50)
            for line in source.split('\n'):
                print(f'    {line}')
            print('    ' + '-' * 50)

print('\n[5] 启动服务器...')
print(f'    服务器地址: http://localhost:5000')
print('=' * 60)
print()

app.run(host='0.0.0.0', port=5000, debug=False)
