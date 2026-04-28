import os
import logging
from flask import Flask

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
