import bcrypt
from datetime import datetime
from typing import Dict, List, Optional
from utils.excel_store import ExcelStore
from account.models.LevelConfigModel import LevelConfig
from account.models.PointRecordModel import PointRecord
from account.models.PurchaseRecordModel import PurchaseRecord


class User:
    COLUMNS = [
        'id', 'username', 'password', 'email', 'phone',
        'level', 'total_points', 'total_spent', 'purchase_count',
        'active', 'is_deleted', 'dt_create', 'dt_update'
    ]
    
    _store = None
    
    @classmethod
    def _get_store(cls):
        if cls._store is None:
            cls._store = ExcelStore('users', cls.COLUMNS, 'id')
        return cls._store
    
    @classmethod
    def _to_user_obj(cls, user_data: Dict) -> 'User':
        user = cls()
        for key, value in user_data.items():
            setattr(user, key, value)
        return user
    
    @classmethod
    def _calculate_level(cls, user_data: Dict) -> str:
        total_points = int(user_data.get('total_points', 0))
        total_spent = float(user_data.get('total_spent', 0))
        purchase_count = int(user_data.get('purchase_count', 0))
        
        return LevelConfig.determine_level(total_points, total_spent, purchase_count)
    
    @classmethod
    def register(cls, username, password, is_active=True):
        store = cls._get_store()
        
        existing = store.get_one(username=username, is_deleted=False)
        if existing:
            return {
                'errcode': 1,
                'errmsg': '添加失败，该登录账号已存在',
            }
        
        try:
            passhash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            now = datetime.now()
            user_data = {
                'username': username,
                'password': passhash,
                'email': '',
                'phone': '',
                'level': LevelConfig.LEVEL_NORMAL,
                'total_points': 0,
                'total_spent': 0.0,
                'purchase_count': 0,
                'active': is_active,
                'is_deleted': False,
                'dt_create': now,
                'dt_update': now,
            }
            
            new_user = store.insert(user_data)
            user_obj = cls._to_user_obj(new_user)
            
            return {
                'errcode': 0,
                'errmsg': 'OK',
                'data': user_obj,
            }
        except Exception as e:
            print(e)
            return {
                'errcode': 500,
                'errmsg': 'Database error occur',
            }
    
    @classmethod
    def login(cls, username, password):
        store = cls._get_store()
        
        user = store.get_one(username=username, is_deleted=False)
        
        if not user:
            return {
                'errcode': 2,
                'errmsg': '此用户不存在'
            }
        
        try:
            stored_password = user.get('password', '')
            if isinstance(stored_password, str):
                stored_password = stored_password.encode('utf-8')
            
            if bcrypt.checkpw(password.encode('utf-8'), stored_password):
                user_obj = cls._to_user_obj(user)
                return {
                    'errcode': 0,
                    'errmsg': 'OK',
                    'data': user_obj,
                }
            else:
                return {
                    'errcode': 1,
                    'errmsg': '密码输入错误,请重新输入',
                }
        except Exception as e:
            print(e)
            return {
                'errcode': 500,
                'errmsg': 'unknow database error occur',
            }
    
    @classmethod
    def get_by_id(cls, user_id: int) -> Optional['User']:
        store = cls._get_store()
        user_data = store.get_by_id(user_id)
        
        if user_data and not user_data.get('is_deleted', False):
            return cls._to_user_obj(user_data)
        return None
    
    @classmethod
    def get_by_username(cls, username: str) -> Optional['User']:
        store = cls._get_store()
        user_data = store.get_one(username=username, is_deleted=False)
        
        if user_data:
            return cls._to_user_obj(user_data)
        return None
    
    @classmethod
    def update_user(cls, user_id: int, **kwargs) -> Optional['User']:
        store = cls._get_store()
        user = store.get_by_id(user_id)
        
        if not user:
            return None
        
        update_data = {}
        allowed_fields = ['email', 'phone', 'active', 'is_deleted', 'dt_update']
        for key, value in kwargs.items():
            if key in allowed_fields:
                update_data[key] = value
        
        if not update_data:
            return cls._to_user_obj(user)
        
        update_data['dt_update'] = datetime.now()
        updated = store.update(user_id, update_data)
        
        if updated:
            return cls._to_user_obj(updated)
        return None
    
    @classmethod
    def add_points(cls, user_id: int, points: int, record_type: str, 
                   description: str = '', source_id: int = None) -> Dict:
        store = cls._get_store()
        user = store.get_by_id(user_id)
        
        if not user:
            return {
                'errcode': 1,
                'errmsg': '用户不存在',
            }
        
        current_points = int(user.get('total_points', 0))
        new_points = current_points + points
        new_points_after = max(new_points, 0)
        
        store.update(user_id, {
            'total_points': new_points_after,
            'dt_update': datetime.now(),
        })
        
        PointRecord.add_record(
            user_id=user_id,
            points=points,
            record_type=record_type,
            points_after=new_points_after,
            description=description,
            source_id=source_id,
        )
        
        cls._check_and_update_level(user_id)
        
        return {
            'errcode': 0,
            'errmsg': 'OK',
            'data': {
                'points_before': current_points,
                'points_added': points,
                'points_after': new_points_after,
            }
        }
    
    @classmethod
    def add_purchase(cls, user_id: int, product_id: int, product_name: str,
                     category: str, price: float, quantity: int = 1) -> Dict:
        store = cls._get_store()
        user = store.get_by_id(user_id)
        
        if not user:
            return {
                'errcode': 1,
                'errmsg': '用户不存在',
            }
        
        points_earned = int(price * quantity)
        
        purchase = PurchaseRecord.add_purchase(
            user_id=user_id,
            product_id=product_id,
            product_name=product_name,
            category=category,
            price=price,
            quantity=quantity,
            points_earned=points_earned,
        )
        
        current_spent = float(user.get('total_spent', 0))
        current_purchases = int(user.get('purchase_count', 0))
        current_points = int(user.get('total_points', 0))
        
        new_spent = current_spent + (price * quantity)
        new_purchases = current_purchases + quantity
        new_points = current_points + points_earned
        
        store.update(user_id, {
            'total_spent': new_spent,
            'purchase_count': new_purchases,
            'total_points': new_points,
            'dt_update': datetime.now(),
        })
        
        PointRecord.add_record(
            user_id=user_id,
            points=points_earned,
            record_type=PointRecord.TYPE_CONSUME_EARN,
            points_after=new_points,
            description=f'购买 {product_name} 获得积分',
            source_id=purchase.get('id'),
        )
        
        cls._check_and_update_level(user_id)
        
        return {
            'errcode': 0,
            'errmsg': 'OK',
            'data': {
                'purchase': purchase,
                'points_earned': points_earned,
            }
        }
    
    @classmethod
    def _check_and_update_level(cls, user_id: int) -> Optional[str]:
        store = cls._get_store()
        user = store.get_by_id(user_id)
        
        if not user:
            return None
        
        new_level = cls._calculate_level(user)
        current_level = user.get('level', LevelConfig.LEVEL_NORMAL)
        
        if new_level != current_level:
            store.update(user_id, {
                'level': new_level,
                'dt_update': datetime.now(),
            })
        
        return new_level
    
    @classmethod
    def get_user_info(cls, user_id: int) -> Optional[Dict]:
        user = cls.get_by_id(user_id)
        
        if not user:
            return None
        
        user_data = {
            'id': user.id,
            'username': user.username,
            'email': getattr(user, 'email', ''),
            'phone': getattr(user, 'phone', ''),
            'level': getattr(user, 'level', LevelConfig.LEVEL_NORMAL),
            'total_points': int(getattr(user, 'total_points', 0)),
            'total_spent': float(getattr(user, 'total_spent', 0)),
            'purchase_count': int(getattr(user, 'purchase_count', 0)),
            'active': getattr(user, 'active', True),
            'dt_create': getattr(user, 'dt_create', None),
        }
        
        level_info = LevelConfig.get_level_info(user_data['level'])
        user_data['level_info'] = level_info
        
        point_summary = PointRecord.get_user_point_summary(user_id)
        user_data['point_summary'] = point_summary
        
        purchase_summary = PurchaseRecord.get_user_purchase_summary(user_id)
        user_data['purchase_summary'] = purchase_summary
        
        return user_data
    
    @classmethod
    def change_password(cls, username, password, new_password, force=False):
        store = cls._get_store()
        
        passhash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
        
        if force:
            user = store.get_one(username=username)
            if not user:
                return {
                    'errcode': 2,
                    'errmsg': 'user does not exist'
                }
            
            store.update(user['id'], {
                'password': passhash,
                'dt_update': datetime.now(),
            })
            
            return {
                'errcode': 0,
                'errmsg': 'OK',
            }
        else:
            ret = cls.login(username, password)
            if ret['errcode'] == 0:
                user = ret['data']
                store.update(user.id, {
                    'password': passhash,
                    'dt_update': datetime.now(),
                })
                return {
                    'errcode': 0,
                    'errmsg': 'OK',
                }
            else:
                return {
                    'errmsg': '对不起，旧密码输入错误',
                    'errcode': 5,
                }
