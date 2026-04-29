from utils.memory_session import Session


session = Session()


class DefaultConfig(object):
    DEBUG = True
    SECRET_KEY = '4e4y>;8i~O=+d8?8!1DTB)Vs9VJiX$<<Dt@~]R_,@Q;tIqk?csY(+YT;V)dU~j=.'
    APP_LOGIN_AUTH_KEY = "sun"
    DATA_DIR = 'data'


try:
    from .local_configs import *
except ModuleNotFoundError as e:
    pass
