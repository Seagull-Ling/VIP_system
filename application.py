import os
import logging
from flask import Flask, jsonify, send_from_directory

from vip_system import configs
from account import instance
from vip_system import session


APP_NAME = 'vip_system'


def init_data():
    from account.models.LevelConfigModel import LevelConfig
    from account.models.ProductModel import Product
    
    LevelConfig.init_default_configs()
    Product.init_default_products()


def create_app():
    app = Flask(APP_NAME)
    app.config.from_object(configs.DefaultConfig)
    config_blueprint(app)
    config_session(app)
    init_data()
    
    @app.route('/')
    def index():
        web_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web')
        return send_from_directory(web_dir, 'index.html')
    
    @app.route('/api/info')
    def api_info():
        return jsonify({
            'name': 'VIP 会员管理系统',
            'version': '2.0',
            'description': '基于 Excel 存储的会员系统，包含等级系统、积分系统、推荐系统',
            'apis': {
                '注册': {
                    'method': 'POST',
                    'url': '/api/v1/register',
                    'params': {'username': '用户名', 'password': '密码'}
                },
                '登录': {
                    'method': 'POST',
                    'url': '/api/v1/login',
                    'params': {'username': '用户名', 'password': '密码'},
                    'returns': {'token': '登录令牌', 'user_info': '用户信息'}
                },
                '退出登录': {
                    'method': 'POST',
                    'url': '/api/v1/logout',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'}
                },
                '用户信息': {
                    'method': 'POST',
                    'url': '/api/v1/user/info',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'},
                    'returns': {'level': '会员等级', 'total_points': '总积分', 'total_spent': '总消费'}
                },
                '积分明细': {
                    'method': 'POST',
                    'url': '/api/v1/user/points',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'},
                    'params': {'limit': '可选，返回数量限制'}
                },
                '每日签到': {
                    'method': 'POST',
                    'url': '/api/v1/user/signin',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'},
                    'returns': {'points_earned': '获得积分', 'current_points': '当前积分'}
                },
                '消费历史': {
                    'method': 'POST',
                    'url': '/api/v1/user/purchases',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'}
                },
                '推荐商品': {
                    'method': 'POST',
                    'url': '/api/v1/user/recommendations',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'}
                },
                '商品列表': {
                    'method': 'POST',
                    'url': '/api/v1/products',
                    'params': {'category': '可选，分类筛选', 'limit': '可选，数量限制'}
                },
                '购买商品': {
                    'method': 'POST',
                    'url': '/api/v1/product/purchase',
                    'headers': {'HTTP-X-TOKEN': '登录令牌'},
                    'params': {'product_id': '商品ID', 'quantity': '购买数量'}
                },
                '会员等级配置': {
                    'method': 'POST',
                    'url': '/api/v1/levels',
                    'description': '查看所有会员等级的升级条件和权益'
                }
            },
            '会员等级': {
                '普通会员': '初始等级，基础权益',
                '银卡会员': '积分≥500, 消费≥1000元, 消费≥5次 → 9.5折',
                '金卡会员': '积分≥2000, 消费≥5000元, 消费≥15次 → 9折',
                '钻石会员': '积分≥10000, 消费≥20000元, 消费≥50次 → 8.5折'
            }
        })
    
    return app


def config_blueprint(app):
    app.register_blueprint(instance, url_prefix='/api/v1')


def config_logger(app):
    log_dir = './var/log/'
    log_filename = 'flask.log'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    config_dict = {
        'filename': log_dir + log_filename,
        'format': '%(asctime)s %(filename)s[line:%(lineno)d] %(levelname)s %(message)s',
    }
    logging.basicConfig(**config_dict)


def config_session(app):
    session.init_app(app)


app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
