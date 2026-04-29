from utils.excel_store import ExcelStore
from typing import Dict, List, Optional
from datetime import datetime
import json


class Product:
    COLUMNS = [
        'id', 'name', 'category', 'price',
        'description', 'tags', 'popularity_score',
        'is_active', 'dt_create', 'dt_update'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('products', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def init_default_products(cls):
        store = cls._get_store()
        existing = store.get_all()
        if existing:
            return
        
        now = datetime.now()
        default_products = [
            {
                'name': '高级护肤套装',
                'category': '美妆护肤',
                'price': 599.0,
                'description': '包含洁面、爽肤水、精华、面霜四件套',
                'tags': '护肤,保湿,抗衰老',
                'popularity_score': 95,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '运动跑鞋',
                'category': '运动户外',
                'price': 799.0,
                'description': '轻量透气，适合日常跑步健身',
                'tags': '跑步,透气,轻量',
                'popularity_score': 90,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '智能手表',
                'category': '数码电子',
                'price': 1999.0,
                'description': '心率监测、运动追踪、消息提醒',
                'tags': '智能,健康,运动',
                'popularity_score': 88,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '有机绿茶礼盒',
                'category': '食品饮料',
                'price': 299.0,
                'description': '精选优质有机绿茶，送礼佳品',
                'tags': '茶叶,有机,健康',
                'popularity_score': 85,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '瑜伽垫',
                'category': '运动户外',
                'price': 129.0,
                'description': '环保TPE材质，防滑耐磨',
                'tags': '瑜伽,健身,防滑',
                'popularity_score': 82,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '无线蓝牙耳机',
                'category': '数码电子',
                'price': 399.0,
                'description': '降噪功能，续航持久',
                'tags': '耳机,蓝牙,降噪',
                'popularity_score': 92,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '保湿面膜套装',
                'category': '美妆护肤',
                'price': 199.0,
                'description': '深层补水，一盒20片装',
                'tags': '面膜,补水,保湿',
                'popularity_score': 87,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'name': '健身蛋白粉',
                'category': '食品饮料',
                'price': 349.0,
                'description': '乳清蛋白粉，增肌必备',
                'tags': '健身,增肌,蛋白质',
                'popularity_score': 80,
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
        ]
        
        for product in default_products:
            store.insert(product)
    
    @classmethod
    def get_all_active(cls) -> List[Dict]:
        store = cls._get_store()
        return store.filter_by(is_active=True)
    
    @classmethod
    def get_by_id(cls, product_id: int) -> Optional[Dict]:
        store = cls._get_store()
        product = store.get_by_id(product_id)
        if product and product.get('is_active'):
            return product
        return None
    
    @classmethod
    def get_by_category(cls, category: str) -> List[Dict]:
        store = cls._get_store()
        products = store.filter_by(category=category, is_active=True)
        products.sort(key=lambda x: x.get('popularity_score', 0), reverse=True)
        return products
    
    @classmethod
    def get_popular_products(cls, limit: int = 10) -> List[Dict]:
        products = cls.get_all_active()
        products.sort(key=lambda x: x.get('popularity_score', 0), reverse=True)
        return products[:limit] if limit else products
    
    @classmethod
    def get_categories(cls) -> List[str]:
        products = cls.get_all_active()
        categories = set()
        for p in products:
            if p.get('category'):
                categories.add(p['category'])
        return list(categories)
