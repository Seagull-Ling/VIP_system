import os
import openpyxl
from openpyxl import Workbook
from datetime import datetime
from typing import Dict, List, Optional, Any
import copy


class ExcelStore:
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    
    def __init__(self, table_name: str, columns: List[str], id_column: str = 'id'):
        self.table_name = table_name
        self.columns = columns
        self.id_column = id_column
        self.file_path = os.path.join(self.DATA_DIR, f'{table_name}.xlsx')
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        if not os.path.exists(self.DATA_DIR):
            os.makedirs(self.DATA_DIR)
        
        if not os.path.exists(self.file_path):
            wb = Workbook()
            ws = wb.active
            ws.title = self.table_name
            ws.append(self.columns)
            wb.save(self.file_path)
    
    def _get_next_id(self, ws) -> int:
        max_id = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] and int(row[0]) > max_id:
                max_id = int(row[0])
        return max_id + 1
    
    def _row_to_dict(self, row: tuple) -> Dict[str, Any]:
        result = {}
        for i, col in enumerate(self.columns):
            if i < len(row):
                value = row[i]
                if col in ['id', 'user_id', 'product_id', 'points', 'points_after', 
                          'amount', 'quantity', 'total_spent', 'purchase_count',
                          'min_points', 'min_spent', 'min_purchases', 'popularity_score']:
                    if value is not None:
                        result[col] = int(value) if isinstance(value, (int, float)) else value
                    else:
                        result[col] = 0 if col in ['points', 'points_after', 'amount', 'quantity',
                                                    'total_spent', 'purchase_count', 'min_points',
                                                    'min_spent', 'min_purchases', 'popularity_score'] else None
                elif col == 'active' or col == 'is_deleted' or col == 'is_active':
                    result[col] = bool(value) if value is not None else False
                elif 'dt_' in col or col in ['dt_create', 'dt_update']:
                    if isinstance(value, datetime):
                        result[col] = value
                    elif value:
                        try:
                            result[col] = datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S')
                        except (ValueError, TypeError):
                            result[col] = value
                    else:
                        result[col] = None
                else:
                    result[col] = value if value is not None else ''
            else:
                result[col] = None
        return result
    
    def _dict_to_row(self, data: Dict[str, Any]) -> List:
        row = []
        for col in self.columns:
            value = data.get(col)
            if col in ['id', 'user_id', 'product_id']:
                row.append(int(value) if value else None)
            elif col == 'active' or col == 'is_deleted' or col == 'is_active':
                row.append(bool(value))
            else:
                row.append(value)
        return row
    
    def insert(self, data: Dict[str, Any]) -> Dict[str, Any]:
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        new_data = copy.deepcopy(data)
        if self.id_column not in new_data or new_data[self.id_column] is None:
            new_data[self.id_column] = self._get_next_id(ws)
        
        row = self._dict_to_row(new_data)
        ws.append(row)
        wb.save(self.file_path)
        
        return new_data
    
    def update(self, record_id: Any, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        id_col_idx = self.columns.index(self.id_column) + 1
        updated_data = None
        
        for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if row[id_col_idx - 1].value == record_id:
                for col_name, value in data.items():
                    if col_name in self.columns:
                        col_idx = self.columns.index(col_name)
                        ws.cell(row=row_idx, column=col_idx + 1, value=value)
                updated_data = self._row_to_dict(tuple(cell.value for cell in ws[row_idx]))
                break
        
        wb.save(self.file_path)
        return updated_data
    
    def delete(self, record_id: Any) -> bool:
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb.active
        
        id_col_idx = self.columns.index(self.id_column)
        deleted = False
        
        for row_idx in range(ws.max_row, 1, -1):
            if ws.cell(row=row_idx, column=id_col_idx + 1).value == record_id:
                ws.delete_rows(row_idx)
                deleted = True
                break
        
        wb.save(self.file_path)
        return deleted
    
    def get_by_id(self, record_id: Any) -> Optional[Dict[str, Any]]:
        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        ws = wb.active
        
        id_col_idx = self.columns.index(self.id_column)
        
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[id_col_idx] == record_id:
                return self._row_to_dict(row)
        
        return None
    
    def get_all(self) -> List[Dict[str, Any]]:
        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        ws = wb.active
        
        results = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            if any(row):
                results.append(self._row_to_dict(row))
        
        return results
    
    def filter_by(self, **kwargs) -> List[Dict[str, Any]]:
        all_records = self.get_all()
        results = []
        
        for record in all_records:
            match = True
            for key, value in kwargs.items():
                if key in self.columns:
                    if record.get(key) != value:
                        match = False
                        break
            if match:
                results.append(record)
        
        return results
    
    def get_one(self, **kwargs) -> Optional[Dict[str, Any]]:
        results = self.filter_by(**kwargs)
        return results[0] if results else None
