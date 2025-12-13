from flask import request, jsonify, g, current_app
from functools import wraps
import jwt
# 创建自己的蓝图实例而不是导入父模块的蓝图
from flask import Blueprint

bp = Blueprint('auth', __name__)

# --- 新增：Token验证装饰器 ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # 检查 'Authorization' 请求头是否存在，并且格式为 'Bearer [token]'
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # 从 "Bearer <token>" 中提取 token 部分
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({"message": "Malformed token format"}), 401

        if not token:
            return jsonify({"message": "Token is missing!"}), 401

        try:
            # 使用在Config中设置的SECRET_KEY来解码和验证token
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            # 将解码后的用户信息（例如用户名）存储在Flask的全局对象g中，以便后续路由使用
            g.current_user = data['username']
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token has expired!"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "Token is invalid!"}), 401

        return f(*args, **kwargs)
    return decorated


@bp.route('/login', methods=['POST'])
def login():
    """
    处理用户登录请求并返回一个Token。
    """
    print("✅ Request successfully routed to the login function in auth.py!")

    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({"error": "Username and password are required."}), 400

    username = data.get('username')
    
    if username == "admin": # 假设验证通过
        print(f"🎉 Login successful for user: {username}")
        # --- 核心修改：生成JWT ---
        token = jwt.encode(
            {'username': username}, # payload: 我们想要在token中存储的信息
            current_app.config['SECRET_KEY'], # 使用我们的密钥
            algorithm="HS256" # 加密算法
        )
        return jsonify({
            "message": "Login successful!",
            "access_token": token # 返回真实的JWT
        })
    else:
        print(f"🚨 Login failed for user: {username}")
        return jsonify({"error": "Invalid credentials"}), 401


# --- 新增：受保护的用户信息路由 ---
@bp.route('/profile', methods=['GET'])
@token_required # 应用我们的"门卫"装饰器
def get_profile():
    """
    返回当前登录用户的信息。
    只有通过token_required验证的请求才能进入这里。
    """
    # 从全局对象g中获取由装饰器存入的用户名
    username = g.current_user 
    
    # 在实际应用中，您会在这里从数据库查询更详细的用户信息
    # user = User.query.filter_by(username=username).first()
    # profile_data = {"username": user.username, "email": user.email, ...}
    
    # 为了演示，我们直接返回一个模拟的用户信息对象
    profile_data = {
        "username": username,
        "email": f"{username}@example.com",
        "role": "Administrator",
        "avatarUrl": f"https://api.multiavatar.com/{username}.png" # 一个有趣的头像API
    }
    
    return jsonify(profile_data)
