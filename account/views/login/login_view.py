#!/usr/bin/env python
# mail: sunjiehuimail@foxmail.com
# author: huihui
# -*- coding: utf-8 -*-


import time
from flask import (request, jsonify)
from flask.views import MethodView
from framework.even_view import PostRPCView
from exc.even_exception import LogicError, RespOK
from account.models.UserModel import User
from account.models.LevelConfigModel import LevelConfig
from api import Api
from vip_system import session


class Register(PostRPCView):
    """
    注册
    """
    decorators = []

    params_dict = {
        "username": "required",
        "password": "required"
    }

    def logic_func(self, params):
        if len(params["username"]) > 20 or len(params["password"]) > 20:
            ret = {
                'errcode': 12001,
                'errmsg': '注册失败，用户名或密码不符合规范',
            }
            raise LogicError(**ret)

        user_dict = User.register(params["username"], params["password"])
        if user_dict['errcode'] != 0:
            raise LogicError(**user_dict)
        
        user_data = {
            "user_id": user_dict["data"].id
        }

        ret = {
            "errcode": 0,
            "data": user_data
        }
        return RespOK(**ret)


class Login(PostRPCView):
    """
    登录
    """
    decorators = []

    params_dict = {
        "username": "required",
        "password": "required"
    }

    def logic_func(self, params):
        if not params["username"] or not params["password"]:
            ret = {
                'errcode': 12009,
                'errmsg': '登录失败，用户名或密码不能为空',
            }
            raise LogicError(**ret)
        
        login_params = {
            'username': str(params["username"]),
            'password': str(params["password"]),
        }
        ret = User.login(**login_params)
        
        if ret['errcode'] != 0:
            ret = {
                'errcode': 12008,
                'errmsg': '登录失败，用户名或密码错误',
            }
            raise LogicError(**ret)
        
        user = ret["data"]
        if not getattr(user, 'active', True):
            ret = {
                'errcode': 12003,
                'errmsg': '您的账号已被禁用，请联系机构管理员'
            }
            raise LogicError(**ret)
        
        token = session.set_session(user.id)
        
        user_info = User.get_user_info(user.id)
        
        ret_data = {
            'token': token,
            'user_info': user_info,
        }
        
        ret = {
            'errcode': 0,
            'errmsg': 'Login OK',
            'data': ret_data
        }
        return RespOK(**ret)


class Logout(PostRPCView):
    """
    退出登录
    """
    params_dict = {}
    
    def logic_func(self, params):
        token = self.request.headers.get('HTTP-X-TOKEN')
        if token:
            session.clear_session(token)
        
        return RespOK(errcode=0, errmsg='Logout ok', data={})
