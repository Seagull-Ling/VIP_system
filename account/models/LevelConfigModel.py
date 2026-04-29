from utils.excel_store import ExcelStore
from typing import Dict, List, Optional
from datetime import datetime


class LevelConfig:
    LEVEL_NORMAL = 'NORMAL'
    LEVEL_SILVER = 'SILVER'
    LEVEL_GOLD = 'GOLD'
    LEVEL_DIAMOND = 'DIAMOND'
    
    LEVEL_NAMES = {
        LEVEL_NORMAL: '普通会员',
        LEVEL_SILVER: '银卡会员',
        LEVEL_GOLD: '金卡会员',
        LEVEL_DIAMOND: '钻石会员',
    }
    
    LEVEL_ORDER = [LEVEL_NORMAL, LEVEL_SILVER, LEVEL_GOLD, LEVEL_DIAMOND]
    
    COLUMNS = [
        'id', 'level_code', 'level_name',
        'min_points', 'min_spent', 'min_purchases',
        'discount_rate', 'benefits', 'is_active',
        'dt_create', 'dt_update'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('level_configs', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def init_default_configs(cls):
        store = cls._get_store()
        existing = store.get_all()
        if existing:
            return
        
        now = datetime.now()
        default_configs = [
            {
                'level_code': cls.LEVEL_NORMAL,
                'level_name': cls.LEVEL_NAMES[cls.LEVEL_NORMAL],
                'min_points': 0,
                'min_spent': 0,
                'min_purchases': 0,
                'discount_rate': 1.0,
                'benefits': '基础会员权益',
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'level_code': cls.LEVEL_SILVER,
                'level_name': cls.LEVEL_NAMES[cls.LEVEL_SILVER],
                'min_points': 500,
                'min_spent': 1000,
                'min_purchases': 5,
                'discount_rate': 0.95,
                'benefits': '9.5折优惠，生日双倍积分',
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'level_code': cls.LEVEL_GOLD,
                'level_name': cls.LEVEL_NAMES[cls.LEVEL_GOLD],
                'min_points': 2000,
                'min_spent': 5000,
                'min_purchases': 15,
                'discount_rate': 0.9,
                'benefits': '9折优惠，生日双倍积分，专属客服',
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
            {
                'level_code': cls.LEVEL_DIAMOND,
                'level_name': cls.LEVEL_NAMES[cls.LEVEL_DIAMOND],
                'min_points': 10000,
                'min_spent': 20000,
                'min_purchases': 50,
                'discount_rate': 0.85,
                'benefits': '8.5折优惠，生日三倍积分，专属客服，优先购买权',
                'is_active': True,
                'dt_create': now,
                'dt_update': now,
            },
        ]
        
        for config in default_configs:
            store.insert(config)
    
    @classmethod
    def get_all_active(cls) -> List[Dict]:
        store = cls._get_store()
        return store.filter_by(is_active=True)
    
    @classmethod
    def get_by_level_code(cls, level_code: str) -> Optional[Dict]:
        store = cls._get_store()
        return store.get_one(level_code=level_code, is_active=True)
    
    @classmethod
    def determine_level(cls, total_points: int, total_spent: float, purchase_count: int) -> str:
        active_configs = cls.get_all_active()
        
        level_configs = {}
        for config in active_configs:
            level_configs[config['level_code']] = config
        
        user_level = cls.LEVEL_NORMAL
        
        for level_code in cls.LEVEL_ORDER:
            if level_code not in level_configs:
                continue
            config = level_configs[level_code]
            
            meets_points = total_points >= int(config.get('min_points', 0))
            meets_spent = total_spent >= float(config.get('min_spent', 0))
            meets_purchases = purchase_count >= int(config.get('min_purchases', 0))
            
            if meets_points and meets_spent and meets_purchases:
                user_level = level_code
        
        return user_level
    
    @classmethod
    def get_level_info(cls, level_code: str) -> Dict:
        config = cls.get_by_level_code(level_code)
        if config:
            return {
                'level_code': config['level_code'],
                'level_name': config['level_name'],
                'discount_rate': float(config.get('discount_rate', 1.0)),
                'benefits': config.get('benefits', ''),
                'requirements': {
                    'min_points': int(config.get('min_points', 0)),
                    'min_spent': float(config.get('min_spent', 0)),
                    'min_purchases': int(config.get('min_purchases', 0)),
                }
            }
        return {
            'level_code': cls.LEVEL_NORMAL,
            'level_name': cls.LEVEL_NAMES[cls.LEVEL_NORMAL],
            'discount_rate': 1.0,
            'benefits': '基础会员权益',
            'requirements': {
                'min_points': 0,
                'min_spent': 0,
                'min_purchases': 0,
            }
        }
