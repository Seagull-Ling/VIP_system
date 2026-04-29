from utils.excel_store import ExcelStore
from typing import Dict, List, Optional
from datetime import datetime


class BrowseRecord:
    COLUMNS = [
        'id', 'user_id', 'product_id', 'dt_create'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('browse_records', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def add_browse(cls, user_id: int, product_id: int) -> Dict:
        store = cls._get_store()
        
        record = {
            'user_id': user_id,
            'product_id': product_id,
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
        
        return records
    
    @classmethod
    def get_user_browse_summary(cls, user_id: int) -> Dict:
        from collections import defaultdict
        
        records = cls.get_by_user_id(user_id)
        
        product_counts = defaultdict(int)
        recent_products = []
        
        for record in records:
            pid = record.get('product_id')
            if pid:
                product_counts[pid] += 1
                if pid not in recent_products:
                    recent_products.append(pid)
        
        sorted_products = sorted(
            product_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            'browse_count': len(records),
            'most_viewed_products': [p[0] for p in sorted_products[:10]],
            'recent_viewed_products': recent_products[:10],
        }
    
    @classmethod
    def get_all_browses(cls) -> List[Dict]:
        store = cls._get_store()
        return store.get_all()
