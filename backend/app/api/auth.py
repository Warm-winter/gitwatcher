"""
认证API模块

该模块提供了用户认证相关的API接口，包括：
1. Token验证装饰器，用于保护需要认证的API路由
2. 用户登录接口，用于获取访问令牌

依赖模块：
- flask：用于创建蓝图和处理HTTP请求
- functools.wraps：用于保留原函数的元信息
- jwt：用于生成和验证JSON Web Token
- User：用户模型，用于数据库查询
- werkzeug.security.check_password_hash：用于验证密码哈希
"""

from flask import request, jsonify, g, current_app
from functools import wraps
import jwt
from flask import Blueprint
from app.models import db, User
from werkzeug.security import check_password_hash

# 创建认证API蓝图
bp = Blueprint('auth', __name__)


def token_required(f):
    """
    Token验证装饰器，用于保护需要认证的API路由
    
    该装饰器会检查请求头中的Authorization字段，验证JWT令牌的有效性。
    如果令牌有效，则将用户名存储到全局对象g中，并继续执行被装饰的函数；
    否则返回相应的错误信息。
    
    参数：
        f (function)：被装饰的路由处理函数
    
    返回：
        function：装饰后的函数
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # 检查请求头中是否包含Authorization字段
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # 从 "Bearer <token>" 格式中提取token部分
                token = auth_header.split(" ")[1]
            except IndexError:
                # 格式错误，返回401状态码
                return jsonify({"message": "令牌格式错误"}), 401

        # 如果没有提供token，返回401状态码
        if not token:
            return jsonify({"message": "缺少令牌！"}), 401

        try:
            # 使用应用密钥解码token，获取用户信息
            decoded_data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            # 将用户名存储到全局对象g中，供后续路由函数使用
            g.current_user = decoded_data['username']
        except jwt.ExpiredSignatureError:
            # 令牌过期，返回401状态码
            return jsonify({"message": "令牌已过期！"}), 401
        except jwt.InvalidTokenError:
            # 令牌无效，返回401状态码
            return jsonify({"message": "令牌无效！"}), 401

        # 令牌有效，继续执行原函数
        return f(*args, **kwargs)

    # 返回装饰器函数
    return decorated


@bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    
    接收用户名和密码，验证成功后生成并返回JWT令牌。
    
    请求方法：POST
    请求路径：/login
    请求体：
        {
            "username": "用户名",
            "password": "密码"
        }
    
    返回：
        成功：
        {
            "message": "登录成功",
            "token": "JWT令牌"
        }
        失败：
        {
            "message": "错误信息"
        }
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    # 检查用户名和密码是否提供
    if not username or not password:
        return jsonify({"message": "缺少用户名或密码"}), 400

    # 在数据库中查找用户
    user = User.query.filter_by(username=username).first()

    # 验证用户是否存在以及密码是否正确
    if user and check_password_hash(user.password_hash, password):
        # 使用用户ID和用户名生成JWT令牌
        token = jwt.encode(
            {'user_id': user.id, 'username': user.username},
            current_app.config['SECRET_KEY'],
            algorithm="HS256"
        )

        # 返回成功信息和令牌
        return jsonify({"message": "登录成功", "token": token}), 200
    else:
        # 验证失败，返回错误信息
        return jsonify({"message": "无效的凭证"}), 401
