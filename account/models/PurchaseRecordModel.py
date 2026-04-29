from utils.excel_store import ExcelStore
from typing import Dict, List, Optional
from datetime import datetime


class PurchaseRecord:
    COLUMNS = [
        'id', 'user_id', 'product_id', 'product_name',
        'category', 'price', 'amount', 'quantity',
        'points_earned', 'dt_create'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('purchase_records', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def add_purchase(cls, user_id: int, product_id: int, product_name: str,
                     category: str, price: float, quantity: int = 1,
                     points_earned: int = 0) -> Dict:
        store = cls._get_store()
        
        amount = price * quantity
        
        purchase = {
            'user_id': user_id,
            'product_id': product_id,
            'product_name': product_name,
            'category': category,
            'price': price,
            'amount': amount,
            'quantity': quantity,
            'points_earned': points_earned,
            'dt_create': datetime.now(),
        }
        
        return store.insert(purchase)
    
    @classmethod
    def get_by_user_id(cls, user_id: int, limit: int = None) -> List[Dict]:
        store = cls._get_store()
        records = store.filter_by(user_id=user_id)
        
        records.sort(key=lambda x: x.get('dt_create', datetime.min), reverse=True)
        
        if limit:
            records = records[:limit]
        
        return records
    
    @classmethod
    def get_user_purchase_summary(cls, user_id: int) -> Dict:
        records = store.filter_by(user_id=user_id) if (store := cls._get_store()) else []
        
        total_spent = 0.0
        total_purchases = 0
        total_points = 0
        categories = set()
        
        for record in records:
            total_spent += float(record.get('amount', 0))
            total_purchases += int(record.get('quantity', 0))
            total_points += int(record.get('points_earned', 0))
            if record.get('category'):
                categories.add(record['category'])
        
        return {
            'total_spent': total_spent,
            'total_purchases': total_purchases,
            'total_points_earned': total_points,
            'purchase_count': len(records),
            'preferred_categories': list(categories),
        }
    
    @classmethod
    def get_all_purchases(cls) -> List[Dict]:
        store = cls._get_store()
        return store.get_all()
    
    @classmethod
    def get_popular_products(cls, limit: int = 10) -> List[Dict]:
        from collections import defaultdict
        
        purchases = cls.get_all_purchases()
        
        product_stats = defaultdict(lambda: {
            'product_id': None,
            'product_name': None,
            'category': None,
            'total_quantity': 0,
            'total_amount': 0.0,
            'purchase_count': 0,
        })
        
        for purchase in purchases:
            pid = purchase.get('product_id')
            if not pid:
                continue
            
            stat = product_stats[pid]
            stat['product_id'] = pid
            if not stat['product_name']:
                stat['product_name'] = purchase.get('product_name', '')
            if not stat['category']:
                stat['category'] = purchase.get('category', '')
            stat['total_quantity'] += int(purchase.get('quantity', 0))
            stat['total_amount'] += float(purchase.get('amount', 0))
            stat['purchase_count'] += 1
        
        sorted_products = sorted(
            product_stats.values(),
            key=lambda x: x['total_quantity'],
            reverse=True
        )
        
        return sorted_products[:limit] if limit else sorted_products
