"""
系统设置API模块

该模块提供了系统设置相关的API接口，包括：
1. 获取系统设置
2. 更新系统设置
3. 测试邮件发送功能
4. 备份系统配置
5. 恢复系统配置

依赖模块：
- flask：用于创建蓝图和处理HTTP请求
- token_required：认证装饰器，用于保护API路由
- 数据库模型：用于数据库操作
- email_utils：用于邮件发送功能
- json：用于处理JSON数据
- datetime：用于生成时间戳
- io：用于处理内存文件
- zipfile：用于创建和读取ZIP文件
- os：用于文件路径操作
- shutil：用于文件操作
"""

from flask import Blueprint, request, jsonify, current_app, send_file
from app.api.auth import token_required
from app.models import db, User, MonitoredProject, Log, AIProvider, SystemSetting
from app.core.email_utils import send_email, get_smtp_settings
from werkzeug.security import generate_password_hash
import json
from datetime import datetime
import io
import zipfile
import os
import shutil

# 创建系统设置API蓝图
bp = Blueprint('settings', __name__, url_prefix='/settings')

# 允许的设置键列表
ALLOWED_SETTINGS = [
    'GMAIL_ADDRESS', 
    'GMAIL_APP_PASSWORD',
    'SMTP_SERVER',
    'SMTP_PORT',
    'SMTP_USERNAME',
    'SMTP_PASSWORD',
    'SMTP_USE_TLS',
    'SMTP_USE_SSL'
]


def bad_request(message):
    """
    返回400错误响应
    
    参数：
        message (str)：错误信息
    
    返回：
        tuple：包含错误信息和状态码的元组
    """
    return jsonify({'error': message}), 400

@bp.route('', methods=['GET'])
@token_required
def get_settings():
    """
    获取所有系统设置
    
    请求方法：GET
    请求路径：/settings
    认证要求：需要有效的JWT令牌
    
    返回：
        系统设置列表
    """
    settings = SystemSetting.query.all()
    return jsonify([{
        'key': setting.key,
        'value': setting.value
    } for setting in settings])

@bp.route('', methods=['POST'])
@token_required
def update_settings():
    """
    更新系统设置
    
    请求方法：POST
    请求路径：/settings
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "setting_key": "setting_value",
            ...
        }
    
    返回：
        更新后的设置列表
    """
    data = request.get_json()
    if not data:
        return bad_request('未提供数据')
    
    updated_settings = []
    for key, value in data.items():
        if key in ALLOWED_SETTINGS:
            setting = SystemSetting.query.filter_by(key=key).first()
            if not setting:
                setting = SystemSetting(key=key, value=str(value))
                db.session.add(setting)
            else:
                setting.value = str(value)
            db.session.commit()
            updated_settings.append({'key': key, 'value': str(value)})
    
    return jsonify(updated_settings)

@bp.route('/test-email', methods=['POST'])
@token_required
def test_email():
    """
    测试邮件发送功能
    
    请求方法：POST
    请求路径：/settings/test-email
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "recipient": "测试收件人邮箱"
        }
    
    返回：
        测试结果
    """
    data = request.get_json()
    if not data or 'recipient' not in data:
        return bad_request('缺少收件人邮箱')
    
    recipient = data['recipient']
    
    # 获取SMTP配置
    smtp_settings = get_smtp_settings()
    
    # 检查必要配置
    required_settings = ['SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME', 'SMTP_PASSWORD']
    for setting in required_settings:
        if setting not in smtp_settings or not smtp_settings[setting]:
            return jsonify({'success': False, 'message': f'缺少必要的SMTP配置: {setting}'}), 400
    
    # 发送测试邮件
    subject = "GitWatcher 邮件配置测试"
    body = "这是一封测试邮件，用于验证您的SMTP配置是否正确。"
    
    try:
        success = send_email(subject, body, recipient)
        if success:
            return jsonify({'success': True, 'message': '测试邮件发送成功'})
        else:
            return jsonify({'success': False, 'message': '测试邮件发送失败'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'发送邮件时出现错误: {str(e)}'}), 500

@bp.route('/backup', methods=['GET'])
@token_required
def backup_settings():
    """
    备份系统配置
    
    请求方法：GET
    请求路径：/settings/backup?modules=account,repositories,logs,ai_providers,email_config
    认证要求：需要有效的JWT令牌
    参数：
        modules (str/list)：需要备份的模块列表，可选值：account, repositories, logs, ai_providers, email_config
    
    返回：
        ZIP格式的备份文件
    """
    # 从查询参数中获取模块列表
    # 处理不同的参数格式：modules[]=xxx&modules[]=yyy 或 modules=xxx,yyy
    modules = request.args.getlist('modules[]')
    if not modules:
        modules = request.args.getlist('modules')
    
    # 如果modules参数只有一个且包含逗号，说明是以逗号分隔的字符串
    if len(modules) == 1 and ',' in modules[0]:
        modules = modules[0].split(',')
    
    # 展平嵌套列表
    flattened_modules = []
    for module in modules:
        if isinstance(module, list):
            flattened_modules.extend(module)
        else:
            flattened_modules.append(module)
    
    modules = flattened_modules
    
    backup_data = {}

    if not modules:
        return jsonify({"code": 400, "message": "No modules selected for backup"}), 400

    # 备份用户数据
    if 'account' in modules:
        users = User.query.all()
        backup_data['users'] = [u.to_dict(include_password=True) for u in users] # 包含密码哈希

    # 备份项目数据
    if 'repositories' in modules:
        projects = MonitoredProject.query.all()
        backup_data['projects'] = [p.to_dict() for p in projects]

    # 备份日志数据
    if 'logs' in modules:
        logs = Log.query.all()
        backup_data['logs'] = [l.to_dict() for l in logs]
    
    # 备份AI服务提供商数据
    if 'ai_providers' in modules:
        providers = AIProvider.query.all()
        backup_data['ai_providers'] = [p.to_dict() for p in providers]

    # 备份邮件配置
    if 'email_config' in modules:
        # 获取所有SMTP相关的配置
        smtp_settings = SystemSetting.query.filter(SystemSetting.key.in_(ALLOWED_SETTINGS)).all()
        # 将配置转换为字典
        email_config = {}
        for setting in smtp_settings:
            email_config[setting.key] = setting.value
        backup_data['email_config'] = email_config

    # 在内存中创建ZIP文件
    mem_file = io.BytesIO()
    with zipfile.ZipFile(mem_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 添加JSON数据
        backup_json = json.dumps(backup_data, indent=2, ensure_ascii=False)
        zipf.writestr('config.json', backup_json)
        
        # 添加用户头像
        uploads_dir = current_app.config.get('UPLOAD_FOLDER', os.path.join(os.getcwd(), 'uploads'))
        avatars_dir = os.path.join(uploads_dir, 'avatars')
        
        if os.path.exists(avatars_dir):
            # 将所有头像文件添加到ZIP中
            for avatar_file in os.listdir(avatars_dir):
                avatar_path = os.path.join(avatars_dir, avatar_file)
                if os.path.isfile(avatar_path):
                    # 计算ZIP中的相对路径
                    arcname = os.path.join('uploads', 'avatars', avatar_file)
                    zipf.write(avatar_path, arcname)
    
    mem_file.seek(0)

    # 生成备份文件名
    filename = f"Gitwatcher-{datetime.now().strftime('%Y%m%d')}.zip"

    # 返回ZIP文件
    return send_file(
        mem_file,
        as_attachment=True,
        download_name=filename,
        mimetype='application/zip'
    )

@bp.route('/restore', methods=['POST'])
@token_required
def restore_settings():
    """
    恢复系统配置
    
    请求方法：POST
    请求路径：/settings/restore
    认证要求：需要有效的JWT令牌
    请求体：
        multipart/form-data格式，包含名为file的ZIP文件
    
    返回：
        恢复结果
    """
    if 'file' not in request.files:
        return jsonify({"code": 400, "message": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"code": 400, "message": "No selected file"}), 400

    if file and file.filename.endswith('.zip'):
        try:
            # 读取ZIP文件内容
            file_content = file.read()
            zip_content = io.BytesIO(file_content)
            zip_content.seek(0)  # 确保文件指针在开头
            
            # 验证ZIP文件格式
            if not zipfile.is_zipfile(zip_content):
                zip_content.seek(0)  # 重置指针以便后续可能的操作
                return jsonify({"code": 400, "message": "Invalid ZIP file: File is not a valid ZIP archive"}), 400
            
            zip_content.seek(0)  # 再次重置指针，确保可以正常读取
            
            with zipfile.ZipFile(zip_content, 'r') as zipf:
                # 检查ZIP文件是否包含config.json
                zip_contents = zipf.namelist()
                if 'config.json' not in zip_contents:
                    return jsonify({"code": 400, "message": "Invalid ZIP file: Missing required config.json file"}), 400
                
                # 提取config.json
                config_data = zipf.read('config.json')
                try:
                    data = json.loads(config_data.decode('utf-8'))
                except json.JSONDecodeError as e:
                    return jsonify({"code": 400, "message": f"Invalid ZIP file: config.json is not valid JSON - {str(e)}"}), 400
                
                # 恢复头像
                uploads_dir = current_app.config.get('UPLOAD_FOLDER', os.path.join(os.getcwd(), 'uploads'))
                avatars_dir = os.path.join(uploads_dir, 'avatars')
                
                # 创建头像目录（如果不存在）
                os.makedirs(avatars_dir, exist_ok=True)
                
                # 提取所有头像文件
                for zip_info in zipf.infolist():
                    if zip_info.filename.startswith('uploads/avatars/') and not zip_info.is_dir():
                        # 创建所需目录
                        target_path = os.path.join(os.getcwd(), zip_info.filename)
                        target_dir = os.path.dirname(target_path)
                        os.makedirs(target_dir, exist_ok=True)
                        
                        # 提取文件
                        with open(target_path, 'wb') as f:
                            f.write(zipf.read(zip_info))
        except zipfile.BadZipFile:
            return jsonify({"code": 400, "message": "Invalid ZIP file: File is corrupted or not a valid ZIP format"}), 400
        except zipfile.LargeZipFile:
            return jsonify({"code": 400, "message": "Invalid ZIP file: File is too large"}), 400
        except IOError as e:
            return jsonify({"code": 400, "message": f"Invalid ZIP file: IO error occurred - {str(e)}"}), 400
        except Exception as e:
            current_app.logger.error(f"Unexpected error while processing ZIP file: {str(e)}")
            return jsonify({"code": 400, "message": f"Invalid ZIP file: An unexpected error occurred - {str(e)}"}), 400

        try:
            with db.session.begin_nested():
                # 根据备份内容清除现有数据
                if 'users' in data:
                    User.query.delete()
                if 'projects' in data:
                    MonitoredProject.query.delete()
                if 'logs' in data:
                    Log.query.delete()
                if 'ai_providers' in data:
                    AIProvider.query.delete()
                if 'email_config' in data:
                    # 删除所有SMTP相关的配置
                    SystemSetting.query.filter(SystemSetting.key.in_(ALLOWED_SETTINGS)).delete()

                # 恢复数据
                if 'users' in data:
                    for user_data in data['users']:
                        db.session.add(User.from_dict(user_data))
                
                if 'projects' in data:
                    for project_data in data['projects']:
                        db.session.add(MonitoredProject.from_dict(project_data))

                if 'logs' in data:
                    for log_data in data['logs']:
                        db.session.add(Log.from_dict(log_data))

                if 'ai_providers' in data:
                    for provider_data in data['ai_providers']:
                        db.session.add(AIProvider.from_dict(provider_data))

                if 'email_config' in data:
                    # 将email_config中的每个键值对转换为独立的SystemSetting记录
                    for key, value in data['email_config'].items():
                        if key in ALLOWED_SETTINGS:
                            setting = SystemSetting(key=key, value=value)
                            db.session.add(setting)

            db.session.commit()
            return jsonify({"code": 200, "message": "Configuration restored successfully"})

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Failed to restore settings: {str(e)}")
            return jsonify({"code": 500, "message": f"An error occurred during restoration: {str(e)}"}), 500
    
    return jsonify({"code": 400, "message": "Invalid file type. Please upload a ZIP file."}), 400


@bp.route('/reset-project', methods=['POST'])
@token_required
def reset_project():
    """
    重置项目到初始状态
    
    请求方法：POST
    请求路径：/settings/reset-project
    认证要求：需要有效的JWT令牌
    
    返回：
        重置结果
    """
    try:
        with db.session.begin_nested():
            # 删除所有用户（除了admin）
            User.query.filter(User.username != 'admin').delete()
            
            # 重置admin密码为默认值
            admin_user = User.query.filter_by(username='admin').first()
            if admin_user:
                admin_user.password_hash = generate_password_hash('admin')
                # 重置admin用户的头像
                admin_user.avatar_url = None
            else:
                # 如果admin用户不存在，创建一个
                admin_user = User(username='admin')
                admin_user.password_hash = generate_password_hash('admin')
                db.session.add(admin_user)
            
            # 删除所有项目配置
            MonitoredProject.query.delete()
            
            # 删除所有日志
            Log.query.delete()
            
            # 删除所有AI模型配置
            AIProvider.query.delete()
            
            # 删除所有系统设置
            SystemSetting.query.delete()

        db.session.commit()
        
        # 删除所有头像文件（保留文件夹）
        avatars_dir = os.path.join(current_app.config.get('UPLOAD_FOLDER', os.path.join(os.getcwd(), 'uploads')), 'avatars')
        if os.path.exists(avatars_dir):
            for file in os.listdir(avatars_dir):
                file_path = os.path.join(avatars_dir, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
        
        return jsonify({"code": 200, "message": "Project has been reset to initial state successfully"})
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to reset project: {str(e)}")
        return jsonify({"code": 500, "message": f"An error occurred during project reset: {str(e)}"}), 500
