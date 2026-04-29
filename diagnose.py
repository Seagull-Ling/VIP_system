import os
import openpyxl
from openpyxl import load_workbook

data_dir = os.path.join(os.path.dirname(__file__), 'data')

print('=' * 60)
print('数据诊断')
print('=' * 60)

files = [
    'users.xlsx',
    'products.xlsx',
    'level_configs.xlsx',
    'point_records.xlsx',
    'purchase_records.xlsx',
]

for filename in files:
    filepath = os.path.join(data_dir, filename)
    print(f'\n[{filename}]')
    
    if not os.path.exists(filepath):
        print('  文件不存在')
        continue
    
    wb = load_workbook(filepath, data_only=True)
    ws = wb.active
    
    print(f'  总行数: {ws.max_row}')
    print(f'  总列数: {ws.max_column}')
    
    if ws.max_row > 0:
        print(f'\n  表头:')
        headers = []
        for cell in ws[1]:
            headers.append(cell.value)
            print(f'    - {cell.value}')
        
        print(f'\n  数据行 ({ws.max_row - 1} 行):')
        for row_idx in range(2, min(ws.max_row + 1, 6)):
            row_data = {}
            for col_idx, header in enumerate(headers):
                cell_value = ws.cell(row=row_idx, column=col_idx + 1).value
                row_data[header] = cell_value
                print(f'    Row {row_idx-1}: {header}={cell_value} (type={type(cell_value).__name__})')
            print()

print('\n' + '=' * 60)
print('诊断完成')
print('=' * 60)
