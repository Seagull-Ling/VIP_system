import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from account.models.ProductModel import Product
from account.models.LevelConfigModel import LevelConfig
from utils.excel_store import ExcelStore

print('=' * 60)
print('调试测试')
print('=' * 60)

# 测试 Product 模型
print('\n[1] 测试 Product.get_all_active()')
products = Product.get_all_active()
print(f'  数量: {len(products)}')
for p in products[:3]:
    print(f'    - {p.get("name")}: is_active={p.get("is_active")} (type={type(p.get("is_active")).__name__})')

# 直接测试 ExcelStore
print('\n[2] 直接测试 ExcelStore')
store = ExcelStore('products', Product.COLUMNS, 'id')
all_records = store.get_all()
print(f'  get_all() 数量: {len(all_records)}')
for r in all_records[:3]:
    print(f'    - {r.get("name")}: is_active={r.get("is_active")} (type={type(r.get("is_active")).__name__})')

# 测试 filter_by
print('\n[3] 测试 filter_by(is_active=True)')
filtered = store.filter_by(is_active=True)
print(f'  数量: {len(filtered)}')

# 测试 filter_by(is_active=False)
print('\n[4] 测试 filter_by(is_active=False)')
filtered_false = store.filter_by(is_active=False)
print(f'  数量: {len(filtered_false)}')

# 测试 LevelConfig
print('\n[5] 测试 LevelConfig.get_all_active()')
levels = LevelConfig.get_all_active()
print(f'  数量: {len(levels)}')
for level in levels:
    print(f'    - {level.get("level_name")}: is_active={level.get("is_active")}')

print('\n' + '=' * 60)
print('调试完成')
print('=' * 60)
