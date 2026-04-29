import urllib.request

print('=' * 60)
print('测试首页 HTML')
print('=' * 60)

try:
    req = urllib.request.Request('http://localhost:5000/', method='GET')
    with urllib.request.urlopen(req, timeout=10) as response:
        print(f'状态码: {response.status}')
        print(f'Content-Type: {response.getheader("Content-Type")}')
        print()
        html = response.read().decode('utf-8')
        print(f'HTML 长度: {len(html)} 字符')
        print()
        print('HTML 前 500 字符:')
        print('-' * 60)
        print(html[:500])
        print()
        if 'VIP 会员管理系统' in html:
            print('✓ 首页包含 "VIP 会员管理系统" 标题')
        if '<!DOCTYPE html>' in html:
            print('✓ 首页是正确的 HTML 格式')
        print('=' * 60)
except Exception as e:
    import traceback
    print(f'错误: {e}')
    traceback.print_exc()
