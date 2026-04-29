from flask import Blueprint

from account.views.login.login_view import Login, Register, Logout
from account.views.user.user_view import (
    UserInfo,
    PointRecords,
    SignIn,
    ProductList,
    PurchaseProduct,
    PurchaseHistory,
    Recommendations,
    LevelConfigList,
)

instance = Blueprint('mod_vip', __name__)

urls = ()

urls += (
    ('/login', Login.as_view("login")),
    ('/register', Register.as_view("register")),
    ('/logout', Logout.as_view("logout")),
)

urls += (
    ('/user/info', UserInfo.as_view("user_info")),
    ('/user/points', PointRecords.as_view("point_records")),
    ('/user/signin', SignIn.as_view("sign_in")),
    ('/user/purchases', PurchaseHistory.as_view("purchase_history")),
    ('/user/recommendations', Recommendations.as_view("recommendations")),
)

urls += (
    ('/products', ProductList.as_view("product_list")),
    ('/product/purchase', PurchaseProduct.as_view("purchase_product")),
)

urls += (
    ('/levels', LevelConfigList.as_view("level_config_list")),
)

methods = ['GET', 'POST']
for path, view in urls:
    instance.add_url_rule(path, view_func=view, methods=methods)
