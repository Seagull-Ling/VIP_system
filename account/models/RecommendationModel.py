from typing import Dict, List, Optional
from collections import defaultdict
from account.models.UserModel import User
from account.models.ProductModel import Product
from account.models.PurchaseRecordModel import PurchaseRecord
from account.models.BrowseRecordModel import BrowseRecord
from account.models.LevelConfigModel import LevelConfig


class RecommendationEngine:
    @classmethod
    def get_recommendations(cls, user_id: int, limit: int = 10) -> List[Dict]:
        user = User.get_by_id(user_id)
        if not user:
            return cls._get_popular_recommendations(limit)
        
        recommendations = []
        seen_product_ids = set()
        
        user_purchases = PurchaseRecord.get_by_user_id(user_id)
        user_browses = BrowseRecord.get_by_user_id(user_id)
        
        preferred_categories = cls._get_user_preferred_categories(user_purchases, user_browses)
        
        if preferred_categories:
            for category in preferred_categories:
                category_products = Product.get_by_category(category)
                for product in category_products:
                    pid = product['id']
                    if pid not in seen_product_ids:
                        recommendations.append({
                            **product,
                            'recommendation_reason': f'基于您对 {category} 类别的偏好',
                            'recommendation_score': 80,
                        })
                        seen_product_ids.add(pid)
        
        popular = cls._get_similar_users_products(user_id, user_purchases)
        for product in popular:
            pid = product['id']
            if pid not in seen_product_ids:
                recommendations.append({
                    **product,
                    'recommendation_reason': '相似用户也购买',
                    'recommendation_score': 70,
                })
                seen_product_ids.add(pid)
        
        user_level = getattr(user, 'level', LevelConfig.LEVEL_NORMAL)
        level_recommendations = cls._get_level_based_recommendations(user_level)
        for product in level_recommendations:
            pid = product['id']
            if pid not in seen_product_ids:
                recommendations.append({
                    **product,
                    'recommendation_reason': f'{LevelConfig.LEVEL_NAMES.get(user_level, user_level)}专享推荐',
                    'recommendation_score': 60,
                })
                seen_product_ids.add(pid)
        
        popular_products = cls._get_popular_recommendations(limit)
        for product in popular_products:
            pid = product['id']
            if pid not in seen_product_ids:
                recommendations.append({
                    **product,
                    'recommendation_reason': '热门推荐',
                    'recommendation_score': 50,
                })
                seen_product_ids.add(pid)
        
        return recommendations[:limit]
    
    @classmethod
    def _get_user_preferred_categories(cls, purchases: List[Dict], 
                                        browses: List[Dict]) -> List[str]:
        category_counts = defaultdict(int)
        
        for purchase in purchases:
            category = purchase.get('category')
            if category:
                category_counts[category] += 2
        
        for browse in browses:
            from account.models.ProductModel import Product
            pid = browse.get('product_id')
            if pid:
                product = Product.get_by_id(pid)
                if product and product.get('category'):
                    category_counts[product['category']] += 1
        
        sorted_categories = sorted(
            category_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [cat[0] for cat in sorted_categories[:3]]
    
    @classmethod
    def _get_similar_users_products(cls, user_id: int, user_purchases: List[Dict]) -> List[Dict]:
        if not user_purchases:
            return []
        
        user_product_ids = set(p.get('product_id') for p in user_purchases if p.get('product_id'))
        
        all_purchases = PurchaseRecord.get_all_purchases()
        
        similar_users = set()
        for purchase in all_purchases:
            if purchase.get('user_id') == user_id:
                continue
            if purchase.get('product_id') in user_product_ids:
                similar_users.add(purchase.get('user_id'))
        
        similar_products = defaultdict(int)
        for purchase in all_purchases:
            if purchase.get('user_id') in similar_users:
                pid = purchase.get('product_id')
                if pid and pid not in user_product_ids:
                    similar_products[pid] += 1
        
        sorted_product_ids = sorted(
            similar_products.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        result = []
        for pid, _ in sorted_product_ids:
            product = Product.get_by_id(pid)
            if product:
                result.append(product)
        
        return result
    
    @classmethod
    def _get_level_based_recommendations(cls, level_code: str) -> List[Dict]:
        level_order = LevelConfig.LEVEL_ORDER
        if level_code not in level_order:
            return []
        
        level_index = level_order.index(level_code)
        
        all_products = Product.get_popular_products(20)
        
        if level_code == LevelConfig.LEVEL_DIAMOND:
            return [p for p in all_products if float(p.get('price', 0)) >= 500][:10]
        elif level_code == LevelConfig.LEVEL_GOLD:
            return [p for p in all_products if 200 <= float(p.get('price', 0)) < 500][:10]
        elif level_code == LevelConfig.LEVEL_SILVER:
            return [p for p in all_products if 100 <= float(p.get('price', 0)) < 300][:10]
        else:
            return [p for p in all_products if float(p.get('price', 0)) < 200][:10]
    
    @classmethod
    def _get_popular_recommendations(cls, limit: int = 10) -> List[Dict]:
        products = Product.get_popular_products(limit)
        return products
    
    @classmethod
    def get_recommendation_stats(cls, user_id: int) -> Dict:
        user = User.get_by_id(user_id)
        if not user:
            return {
                'recommendations_available': False,
                'user_exists': False,
            }
        
        user_purchases = PurchaseRecord.get_by_user_id(user_id)
        user_browses = BrowseRecord.get_by_user_id(user_id)
        
        purchase_categories = set()
        for p in user_purchases:
            if p.get('category'):
                purchase_categories.add(p['category'])
        
        preferred_categories = cls._get_user_preferred_categories(user_purchases, user_browses)
        
        return {
            'recommendations_available': True,
            'user_exists': True,
            'user_level': getattr(user, 'level', LevelConfig.LEVEL_NORMAL),
            'purchase_count': len(user_purchases),
            'browse_count': len(user_browses),
            'purchase_categories': list(purchase_categories),
            'preferred_categories': preferred_categories,
        }
