#!/usr/bin/env python
# -*- coding: utf-8 -*-

import time
from framework.even_view import PostRPCView
from exc.even_exception import LogicError, RespOK
from account.models.UserModel import User
from account.models.PointRecordModel import PointRecord
from account.models.PurchaseRecordModel import PurchaseRecord
from account.models.ProductModel import Product
from account.models.RecommendationModel import RecommendationEngine
from account.models.LevelConfigModel import LevelConfig
from vip_system import session


class UserInfo(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {}
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        user_info = User.get_user_info(user_id)
        
        if not user_info:
            raise LogicError(errcode=12004, errmsg='用户不存在')
        
        return RespOK(errcode=0, data=user_info)


class PointRecords(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {
        "limit": "optional",
    }
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        limit = params.get('limit', 20)
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 20
        
        records = PointRecord.get_by_user_id(user_id, limit=limit)
        
        summary = PointRecord.get_user_point_summary(user_id)
        
        result = {
            'records': records,
            'summary': summary,
        }
        return RespOK(errcode=0, data=result)


class SignIn(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {}
    
    SIGN_IN_POINTS = 10
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        user = User.get_by_id(user_id)
        if not user:
            raise LogicError(errcode=12004, errmsg='用户不存在')
        
        result = User.add_points(
            user_id=user_id,
            points=self.SIGN_IN_POINTS,
            record_type=PointRecord.TYPE_SIGN_IN,
            description='每日签到获得积分',
        )
        
        if result['errcode'] != 0:
            raise LogicError(errcode=12005, errmsg='签到失败')
        
        user_info = User.get_user_info(user_id)
        
        result_data = {
            'points_earned': self.SIGN_IN_POINTS,
            'current_points': user_info.get('total_points', 0),
            'level': user_info.get('level', LevelConfig.LEVEL_NORMAL),
            'level_name': user_info.get('level_info', {}).get('level_name', ''),
        }
        return RespOK(errcode=0, data=result_data)


class ProductList(PostRPCView):
    NEED_LOGIN = False
    
    params_dict = {
        "category": "optional",
        "limit": "optional",
    }
    
    def logic_func(self, params):
        category = params.get('category')
        limit = params.get('limit', 20)
        
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 20
        
        if category:
            products = Product.get_by_category(category)
        else:
            products = Product.get_popular_products(limit)
        
        result = {
            'products': products[:limit] if limit else products,
            'total': len(products),
            'categories': Product.get_categories(),
        }
        return RespOK(errcode=0, data=result)


class PurchaseProduct(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {
        "product_id": "required",
        "quantity": "optional",
    }
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        product_id = params.get('product_id')
        quantity = params.get('quantity', 1)
        
        try:
            product_id = int(product_id)
            quantity = int(quantity)
            if quantity <= 0:
                raise ValueError()
        except (ValueError, TypeError):
            raise LogicError(errcode=12001, errmsg='参数错误')
        
        product = Product.get_by_id(product_id)
        if not product:
            raise LogicError(errcode=12006, errmsg='商品不存在')
        
        result = User.add_purchase(
            user_id=user_id,
            product_id=product['id'],
            product_name=product['name'],
            category=product['category'],
            price=float(product.get('price', 0)),
            quantity=quantity,
        )
        
        if result['errcode'] != 0:
            raise LogicError(errcode=12007, errmsg='购买失败')
        
        user_info = User.get_user_info(user_id)
        
        result_data = {
            'purchase': result['data']['purchase'],
            'points_earned': result['data']['points_earned'],
            'current_points': user_info.get('total_points', 0),
            'total_spent': user_info.get('total_spent', 0),
            'level': user_info.get('level', LevelConfig.LEVEL_NORMAL),
            'level_name': user_info.get('level_info', {}).get('level_name', ''),
        }
        return RespOK(errcode=0, data=result_data)


class PurchaseHistory(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {
        "limit": "optional",
    }
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        limit = params.get('limit', 20)
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 20
        
        records = PurchaseRecord.get_by_user_id(user_id, limit=limit)
        summary = PurchaseRecord.get_user_purchase_summary(user_id)
        
        result = {
            'records': records,
            'summary': summary,
        }
        return RespOK(errcode=0, data=result)


class Recommendations(PostRPCView):
    NEED_LOGIN = True
    
    params_dict = {
        "limit": "optional",
    }
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if not token:
            raise LogicError(errcode=12004, errmsg='未登录')
        
        from vip_system import session as ses
        user_id = ses.get_session(token)
        if not user_id:
            raise LogicError(errcode=12004, errmsg='登录已过期')
        
        limit = params.get('limit', 10)
        try:
            limit = int(limit)
        except (ValueError, TypeError):
            limit = 10
        
        recommendations = RecommendationEngine.get_recommendations(user_id, limit=limit)
        stats = RecommendationEngine.get_recommendation_stats(user_id)
        
        result = {
            'recommendations': recommendations,
            'stats': stats,
        }
        return RespOK(errcode=0, data=result)


class LevelConfigList(PostRPCView):
    NEED_LOGIN = False
    
    params_dict = {}
    
    def logic_func(self, params):
        configs = LevelConfig.get_all_active()
        
        result = []
        for config in configs:
            result.append(LevelConfig.get_level_info(config['level_code']))
        
        result.sort(key=lambda x: LevelConfig.LEVEL_ORDER.index(x['level_code']) 
                     if x['level_code'] in LevelConfig.LEVEL_ORDER else 999)
        
        result_data = {
            'levels': result,
            'level_order': LevelConfig.LEVEL_ORDER,
        }
        return RespOK(errcode=0, data=result_data)
