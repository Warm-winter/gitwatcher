"""
用户API模块

该模块提供了用户相关的API接口，包括：
1. 获取用户资料
2. 更新用户资料
3. 上传用户头像

依赖模块：
- flask：用于创建蓝图和处理HTTP请求
- token_required：认证装饰器，用于保护API路由
- User：用户模型，用于数据库查询
- os：用于文件路径操作
- uuid：用于生成唯一文件名
- werkzeug.utils.secure_filename：用于生成安全文件名
"""

from flask import jsonify, g, Blueprint, request
from .auth import token_required
from app.models import db, User
import os
import uuid
from werkzeug.utils import secure_filename

# 头像上传配置
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'uploads', 'avatars')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}  # 允许的图片格式
MAX_FILE_SIZE = 2 * 1024 * 1024  # 最大文件大小：2MB


def allowed_file(filename):
    """
    检查文件名是否允许上传
    
    参数：
        filename (str)：文件名
    
    返回：
        bool：如果文件扩展名在允许列表中，返回True，否则返回False
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 创建用户API蓝图
bp = Blueprint('user', __name__, url_prefix='/user')


@bp.route('/profile', methods=['GET'])
@token_required
def get_user_profile():
    """
    获取用户资料
    
    请求方法：GET
    请求路径：/user/profile
    认证要求：需要有效的JWT令牌
    
    返回：
        成功：
        {
            "code": 200,
            "message": "用户资料获取成功",
            "data": {
                "username": "用户名",
                "avatarUrl": "头像URL"
            }
        }
        失败：
        {
            "code": 404,
            "message": "用户未找到"
        }
    """
    # 从全局对象g中获取当前用户名（由token_required装饰器设置）
    user = User.query.filter_by(username=g.current_user).first()

    if not user:
        return jsonify({"code": 404, "message": "用户未找到"}), 404

    # 返回用户资料，为头像URL提供默认值
    avatar_url = user.avatar_url if user.avatar_url else "https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png"
    return jsonify({
        "code": 200,
        "message": "用户资料获取成功",
        "data": {
            "username": user.username,
            "avatarUrl": avatar_url
        }
    }), 200


@bp.route('/profile', methods=['PUT'])
@token_required
def update_user_profile():
    """
    更新用户资料
    
    请求方法：PUT
    请求路径：/user/profile
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "username": "新用户名（可选）",
            "newPassword": "新密码（可选）",
            "confirmPassword": "确认密码（可选，与新密码一起提供）"
        }
    
    返回：
        成功：
        {
            "code": 200,
            "message": "用户资料更新成功",
            "data": {
                "username": "新用户名"
            }
        }
        失败：
        {
            "code": 400,
            "message": "错误信息"
        }
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "未提供数据"}), 400

    # 获取当前用户
    current_username = g.current_user
    user = User.query.filter_by(username=current_username).first()
    
    if not user:
        return jsonify({"code": 404, "message": "用户未找到"}), 404

    # 更新用户名（如果提供）
    new_username = data.get('username')
    if new_username:
        # 检查新用户名是否已被其他用户使用
        existing_user = User.query.filter_by(username=new_username).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({"code": 400, "message": "用户名已存在"}), 400
        user.username = new_username

    # 更新密码（如果提供）
    new_password = data.get('newPassword')
    confirm_password = data.get('confirmPassword')
    
    if new_password:
        # 验证密码一致性
        if new_password != confirm_password:
            return jsonify({"code": 400, "message": "密码不一致"}), 400
        
        # 设置新密码
        user.set_password(new_password)

    # 提交更改到数据库
    try:
        db.session.commit()
        return jsonify({
            "code": 200, 
            "message": "用户资料更新成功",
            "data": {
                "username": user.username
            }
        }), 200
    except Exception as e:
        # 发生异常时回滚事务
        db.session.rollback()
        return jsonify({"code": 500, "message": "更新用户资料失败"}), 500


@bp.route('/avatar', methods=['POST'])
@token_required
def upload_avatar():
    """
    上传用户头像
    
    请求方法：POST
    请求路径：/user/avatar
    认证要求：需要有效的JWT令牌
    请求体：multipart/form-data格式，包含名为avatar的文件字段
    
    返回：
        成功：
        {
            "code": 200,
            "message": "头像上传成功",
            "data": {
                "avatarUrl": "新头像URL"
            }
        }
        失败：
        {
            "code": 400,
            "message": "错误信息"
        }
    """
    # 检查请求中是否包含文件
    if 'avatar' not in request.files:
        return jsonify({"code": 400, "message": "未提供文件"}), 400
    
    file = request.files['avatar']
    if file.filename == '':
        return jsonify({"code": 400, "message": "未选择文件"}), 400
    
    # 验证文件类型是否允许
    if file and allowed_file(file.filename):
        # 确保上传目录存在
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        
        # 生成安全的文件名
        filename = secure_filename(file.filename)
        # 提取文件扩展名
        file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'jpg'
        # 生成唯一的文件名，避免冲突
        unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # 保存文件到服务器
        file.save(filepath)
        
        # 构造头像URL并保存到数据库
        avatar_url = f"/uploads/avatars/{unique_filename}"
        user = User.query.filter_by(username=g.current_user).first()
        if user:
            user.avatar_url = avatar_url
            db.session.commit()
        
        # 返回新头像URL
        return jsonify({
            "code": 200,
            "message": "头像上传成功",
            "data": {
                "avatarUrl": avatar_url
            }
        }), 200
    else:
        return jsonify({"code": 400, "message": "无效的文件类型"}), 400
