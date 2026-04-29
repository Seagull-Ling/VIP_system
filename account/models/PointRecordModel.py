from utils.excel_store import ExcelStore
from typing import Dict, List, Optional
from datetime import datetime


class PointRecord:
    TYPE_CONSUME_EARN = 'CONSUME_EARN'
    TYPE_SIGN_IN = 'SIGN_IN'
    TYPE_MANUAL_ADD = 'MANUAL_ADD'
    TYPE_MANUAL_SUBTRACT = 'MANUAL_SUBTRACT'
    TYPE_EXCHANGE = 'EXCHANGE'
    TYPE_EXPIRE = 'EXPIRE'
    
    TYPE_NAMES = {
        TYPE_CONSUME_EARN: '消费获得',
        TYPE_SIGN_IN: '签到获得',
        TYPE_MANUAL_ADD: '手动增加',
        TYPE_MANUAL_SUBTRACT: '手动扣减',
        TYPE_EXCHANGE: '积分兑换',
        TYPE_EXPIRE: '积分过期',
    }
    
    COLUMNS = [
        'id', 'user_id', 'points', 'points_after',
        'record_type', 'description', 'source_id',
        'dt_create'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('point_records', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def add_record(cls, user_id: int, points: int, record_type: str, 
                   points_after: int, description: str = '', source_id: int = None) -> Dict:
        store = cls._get_store()
        
        record = {
            'user_id': user_id,
            'points': points,
            'points_after': points_after,
            'record_type': record_type,
            'description': description or cls.TYPE_NAMES.get(record_type, ''),
            'source_id': source_id,
            'dt_create': datetime.now(),
        }
        
        return store.insert(record)
    
    @classmethod
    def get_by_user_id(cls, user_id: int, limit: int = None) -> List[Dict]:
        store = cls._get_store()
        records = store.filter_by(user_id=user_id)
        
        records.sort(key=lambda x: x.get('dt_create', datetime.min), reverse=True)
        
        if limit:
            records = records[:limit]
        
        for record in records:
            record['record_type_name'] = cls.TYPE_NAMES.get(
                record.get('record_type'), 
                record.get('record_type', '')
            )
        
        return records
    
    @classmethod
    def get_user_point_summary(cls, user_id: int) -> Dict:
        records = cls.get_by_user_id(user_id)
        
        total_earned = 0
        total_spent = 0
        
        for record in records:
            points = record.get('points', 0)
            if points > 0:
                total_earned += points
            else:
                total_spent += abs(points)
        
        current_points = 0
        if records:
            latest = records[0]
            current_points = latest.get('points_after', 0)
        
        return {
            'total_earned': total_earned,
            'total_spent': total_spent,
            'current_points': current_points,
            'record_count': len(records),
        }
