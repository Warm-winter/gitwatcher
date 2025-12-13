"""
日志管理API模块

该模块提供了日志相关的API接口，包括：
1. 获取日志列表
2. 根据项目ID获取日志
3. 获取日志详情
4. 获取日志设置
5. 更新日志设置

依赖模块：
- flask：用于创建蓝图和处理HTTP请求
- token_required：认证装饰器，用于保护API路由
- 数据库模型：用于数据库操作
"""

from flask import Blueprint, request, jsonify
from app.models import db, Log, MonitoredProject, SystemSetting
from app.api.auth import token_required

# 创建日志管理API蓝图
bp = Blueprint('logs', __name__, url_prefix='/logs')

@bp.route('', methods=['GET'])
@token_required
def get_logs():
    """
    获取日志列表
    
    请求方法：GET
    请求路径：/logs
    认证要求：需要有效的JWT令牌
    
    返回：
        日志列表，按时间倒序排列
    """
    # 获取日志设置
    save_type = get_system_setting('log_save_type', 'all')
    
    # 根据保存类型过滤日志
    query = Log.query
    if save_type == 'success':
        query = query.filter_by(status='success')
    elif save_type == 'error':
        query = query.filter_by(status='error')
    
    logs = query.order_by(Log.timestamp.desc()).all()
    return jsonify([log_to_dict(log) for log in logs])

@bp.route('/project/<int:project_id>', methods=['GET'])
@token_required
def get_logs_by_project(project_id):
    """
    根据项目ID获取日志
    
    请求方法：GET
    请求路径：/logs/project/{project_id}
    认证要求：需要有效的JWT令牌
    参数：
        project_id (int)：项目ID
    
    返回：
        指定项目的日志列表，按时间倒序排列
    """
    # 获取日志设置
    save_type = get_system_setting('log_save_type', 'all')
    
    # 根据保存类型过滤日志
    query = Log.query.filter_by(project_id=project_id)
    if save_type == 'success':
        query = query.filter_by(status='success')
    elif save_type == 'error':
        query = query.filter_by(status='error')
    
    logs = query.order_by(Log.timestamp.desc()).all()
    return jsonify([log_to_dict(log) for log in logs])

@bp.route('/<int:id>', methods=['GET'])
@token_required
def get_log_detail(id):
    """
    获取日志详情
    
    请求方法：GET
    请求路径：/logs/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：日志ID
    
    返回：
        日志详情
    """
    log = Log.query.get_or_404(id)
    return jsonify(log_to_dict(log))

@bp.route('/settings', methods=['GET'])
@token_required
def get_log_settings():
    """
    获取日志设置
    
    请求方法：GET
    请求路径：/logs/settings
    认证要求：需要有效的JWT令牌
    
    返回：
        日志设置，包括最大日志数和保存类型
    """
    max_logs = int(get_system_setting('log_max_logs', '30'))
    save_type = get_system_setting('log_save_type', 'all')
    
    settings = {
        'maxLogs': max_logs,
        'saveType': save_type
    }
    return jsonify(settings)

@bp.route('/settings', methods=['PUT'])
@token_required
def update_log_settings():
    """
    更新日志设置
    
    请求方法：PUT
    请求路径：/logs/settings
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "maxLogs": 最大日志数,
            "saveType": "保存类型（all/success/error）"
        }
    
    返回：
        更新后的设置
    """
    data = request.get_json()
    
    # 更新最大日志数设置
    if 'maxLogs' in data:
        update_system_setting('log_max_logs', str(data['maxLogs']))
    
    # 更新保存类型设置
    if 'saveType' in data:
        update_system_setting('log_save_type', data['saveType'])
    
    return jsonify(data)

def get_system_setting(key, default_value):
    """
    获取系统设置值
    
    参数：
        key (str)：设置键名
        default_value (str)：默认值
    
    返回：
        str：系统设置值，如果不存在则返回默认值
    """
    setting = SystemSetting.query.filter_by(key=key).first()
    return setting.value if setting else default_value

def update_system_setting(key, value):
    """
    更新系统设置值
    
    参数：
        key (str)：设置键名
        value (str)：设置值
    """
    setting = SystemSetting.query.filter_by(key=key).first()
    if setting:
        setting.value = value
    else:
        setting = SystemSetting(key=key, value=value)
        db.session.add(setting)
    db.session.commit()

def log_to_dict(log):
    """
    将Log对象转换为字典以便JSON序列化
    
    参数：
        log (Log)：日志对象
    
    返回：
        dict：包含日志信息的字典
    """
    project = MonitoredProject.query.get(log.project_id)
    return {
        'id': log.id,
        'project_id': log.project_id,
        'project_name': project.name if project else 'Unknown',
        'timestamp': log.timestamp.isoformat() + 'Z',  # 明确标识为UTC时间
        'status': log.status,
        'details': log.details,
        'commit_hash': log.commit_hash,
        'commit_time': log.commit_time.isoformat() + 'Z' if log.commit_time else None,  # 明确标识为UTC时间
        'email_sent_time': log.email_sent_time.isoformat() + 'Z' if log.email_sent_time else None,  # 明确标识为UTC时间
        # 详细信息字段
        'ai_call_records': log.ai_call_records,
        'smtp_call_time': log.smtp_call_time.isoformat() + 'Z' if log.smtp_call_time else None,  # 明确标识为UTC时间
        'email_content': log.email_content,
        'error_details': log.error_details
    }
