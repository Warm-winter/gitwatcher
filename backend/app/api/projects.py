"""
项目API模块

该模块提供了被监控Git项目的所有API接口，包括：
1. 创建项目
2. 获取项目列表
3. 获取单个项目详情
4. 更新项目信息
5. 启用/禁用项目
6. 手动触发项目更新
7. 获取项目重试状态
8. 取消项目重试
9. 删除项目

依赖模块：
- flask：用于创建蓝图和处理HTTP请求
- token_required：认证装饰器，用于保护API路由
- MonitoredProject：项目模型，用于数据库操作
- db：Flask-SQLAlchemy实例
- 错误处理函数：用于返回标准化错误响应
- 定时任务管理函数：用于添加、移除和更新项目的定时任务
"""

from flask import Blueprint, request, jsonify
from app.api.auth import token_required
from app.models import db, MonitoredProject
from app.api.errors import bad_request
from app import add_project_job, remove_project_job, update_project_job

bp = Blueprint('projects', __name__, url_prefix='/projects')

@bp.route('', methods=['POST'])
@token_required
def create_project():
    """
    创建新项目
    
    请求方法：POST
    请求路径：/projects
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "name": "项目名称",
            "repo_url": "Git仓库URL",
            "recipient_email": "通知收件人邮箱",
            "interval_hours": 检查间隔（小时，可选，默认24）,
            "notify_on_update": 是否在更新时通知（可选，默认True）,
            "include_changelog": 通知中是否包含变更日志（可选，默认True）,
            "translate_changelog": 是否翻译变更日志（可选，默认False）,
            "translation_language": 翻译目标语言（可选，默认中文）,
            "summarize_changelog": 是否总结变更日志（可选，默认False）,
            "ai_provider_id": 用于翻译和总结的AI服务提供商ID（可选）,
            "html_generator_ai_provider_id": 用于生成HTML的AI服务提供商ID（可选）,
            "generate_html_email": 是否生成HTML格式邮件（可选，默认False）
        }
    
    返回：
        成功：创建的项目信息
        失败：错误信息
    """
    data = request.get_json()
    # 检查必填字段
    if not data or not data.get('name') or not data.get('repo_url') or not data.get('recipient_email'):
        return bad_request('缺少必填字段')

    # 检查是否已存在相同URL的项目
    existing_project = MonitoredProject.query.filter_by(repo_url=data['repo_url']).first()
    if existing_project:
        return bad_request('已存在使用该仓库URL的项目')

    # 创建项目对象，使用默认提示词
    project = MonitoredProject(
        name=data['name'],
        repo_url=data['repo_url'],
        recipient_email=data['recipient_email'],
        interval_hours=data.get('interval_hours', 24),
        notify_on_update=data.get('notify_on_update', True),
        include_changelog=data.get('include_changelog', True),
        translate_changelog=data.get('translate_changelog', False),
        translation_language=data.get('translation_language', '中文'),
        summarize_changelog=data.get('summarize_changelog', False),
        ai_provider_id=data.get('ai_provider_id'),
        # 默认翻译提示词
        translation_prompt='请直接将以下Git更新日志翻译为中文，不要添加任何解释性文字：\n\n{changelog}',
        # 默认总结提示词
        summary_prompt='请直接总结以下Git更新日志的主要内容，不要添加任何解释性文字：\n\n{changelog}',
        html_generator_ai_provider_id=data.get('html_generator_ai_provider_id'),
        # 默认HTML生成提示词
        html_generation_prompt='''请根据以下信息直接生成一个精美的HTML邮件，不要添加任何解释性文字，不要使用代码块格式：

项目名称：{repo_name}
更新时间：{update_time}
更新日志：
{changelog}

功能总结：
{summary}

项目地址：{repo_url}

要求：
1. 生成一个结构清晰、美观的HTML邮件
2. 使用适当的CSS样式使邮件易于阅读
3. 突出显示重要信息如项目名称和更新时间
4. 保持专业和清晰的布局
5. 直接输出HTML代码，不要使用Markdown代码块格式''',
        generate_html_email=data.get('generate_html_email', False)
    )
    
    # 保存项目到数据库
    db.session.add(project)
    db.session.commit()
    
    # 为启用的项目添加定时任务
    if project.is_enabled:
        add_project_job(project.id, project.interval_hours)
    
    return jsonify(project_to_dict(project)), 201

@bp.route('', methods=['GET'])
@token_required
def get_projects():
    """
    获取所有项目列表
    
    请求方法：GET
    请求路径：/projects
    认证要求：需要有效的JWT令牌
    
    返回：
        项目列表
    """
    projects = MonitoredProject.query.all()
    return jsonify([project_to_dict(p) for p in projects])

@bp.route('/<int:id>', methods=['GET'])
@token_required
def get_project(id):
    """
    获取单个项目详情
    
    请求方法：GET
    请求路径：/projects/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        项目详情
    """
    project = MonitoredProject.query.get_or_404(id)
    return jsonify(project_to_dict(project))

@bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_project(id):
    """
    更新项目信息
    
    请求方法：PUT
    请求路径：/projects/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    请求体：
        同创建项目请求体（可选字段）
    
    返回：
        更新后的项目信息
    """
    project = MonitoredProject.query.get_or_404(id)
    data = request.get_json()
    
    # 更新项目字段
    project.name = data.get('name', project.name)
    project.repo_url = data.get('repo_url', project.repo_url)
    project.recipient_email = data.get('recipient_email', project.recipient_email)
    if 'interval_hours' in data:
        project.interval_hours = data['interval_hours']
    project.is_enabled = data.get('is_enabled', project.is_enabled)
    
    # 更新通知和AI处理相关字段
    project.notify_on_update=data.get('notify_on_update', project.notify_on_update)
    project.include_changelog=data.get('include_changelog', project.include_changelog)
    project.translate_changelog=data.get('translate_changelog', project.translate_changelog)
    project.translation_language=data.get('translation_language', project.translation_language)
    project.summarize_changelog=data.get('summarize_changelog', project.summarize_changelog)
    project.ai_provider_id=data.get('ai_provider_id', project.ai_provider_id)
    
    # 始终使用默认提示词，忽略用户提交的提示词
    project.translation_prompt='请直接将以下Git更新日志翻译为中文，不要添加任何解释性文字：\n\n{changelog}'
    project.summary_prompt='请直接总结以下Git更新日志的主要内容，不要添加任何解释性文字：\n\n{changelog}'
    project.html_generator_ai_provider_id=data.get('html_generator_ai_provider_id', project.html_generator_ai_provider_id)
    project.html_generation_prompt='''请根据以下信息直接生成一个精美的HTML邮件，不要添加任何解释性文字，不要使用代码块格式：

项目名称：{repo_name}
更新时间：{update_time}
更新日志：
{changelog}

功能总结：
{summary}

项目地址：{repo_url}

要求：
1. 生成一个结构清晰、美观的HTML邮件
2. 使用适当的CSS样式使邮件易于阅读
3. 突出显示重要信息如项目名称和更新时间
4. 保持专业和清晰的布局
5. 直接输出HTML代码，不要使用Markdown代码块格式'''
    project.generate_html_email=data.get('generate_html_email', project.generate_html_email)

    # 保存更新到数据库
    db.session.commit()
    
    # 更新项目的定时任务
    if project.is_enabled:
        update_project_job(project.id, project.interval_hours)
    else:
        remove_project_job(project.id)
    
    return jsonify(project_to_dict(project))

@bp.route('/<int:id>/enable', methods=['PUT'])
@token_required
def enable_project(id):
    """
    启用项目
    
    请求方法：PUT
    请求路径：/projects/{id}/enable
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        启用后的项目信息
    """
    project = MonitoredProject.query.get_or_404(id)
    project.is_enabled = True
    db.session.commit()
    # 为启用的项目添加定时任务
    add_project_job(project.id, project.interval_hours)
    return jsonify(project_to_dict(project))

@bp.route('/<int:id>/disable', methods=['PUT'])
@token_required
def disable_project(id):
    """
    禁用项目
    
    请求方法：PUT
    请求路径：/projects/{id}/disable
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        禁用后的项目信息
    """
    project = MonitoredProject.query.get_or_404(id)
    project.is_enabled = False
    db.session.commit()
    # 移除禁用项目的定时任务
    remove_project_job(project.id)
    return jsonify(project_to_dict(project))

@bp.route('/<int:id>/update', methods=['POST'])
@token_required
def update_project_now(id):
    """
    手动触发项目更新检查（异步）
    
    请求方法：POST
    请求路径：/projects/{id}/update
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        更新检查启动状态
    """
    from app.tasks import check_single_project
    project = MonitoredProject.query.get_or_404(id)
    
    try:
        # 异步执行更新检查
        check_single_project(id)
        return jsonify({
            'message': '项目更新检查已启动',
            'project': project_to_dict(project)
        })
    except Exception as e:
        return bad_request(f'更新检查启动失败: {str(e)}')

@bp.route('/<int:id>/retry-status', methods=['GET'])
@token_required
def get_project_retry_status(id):
    """
    获取项目重试状态
    
    请求方法：GET
    请求路径：/projects/{id}/retry-status
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        项目重试状态信息
    """
    project = MonitoredProject.query.get_or_404(id)
    return jsonify({
        'is_retrying': project.is_retrying,
        'retry_count': project.retry_count,
        'last_check_failure_time': project.last_check_failure_time.isoformat() if project.last_check_failure_time else None
    })

@bp.route('/<int:id>/cancel-retry', methods=['POST'])
@token_required
def cancel_project_retry(id):
    """
    取消项目重试
    
    请求方法：POST
    请求路径：/projects/{id}/cancel-retry
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        取消重试结果
    """
    project = MonitoredProject.query.get_or_404(id)
    # 重置重试相关字段并设置取消标记
    project.is_retrying = False
    project.retry_count = 0
    project.last_check_failure_time = None
    project.is_cancelled = True
    db.session.commit()
    return jsonify({'message': '重试已取消'})

@bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_project(id):
    """
    删除项目
    
    请求方法：DELETE
    请求路径：/projects/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：项目ID
    
    返回：
        删除结果
    """
    project = MonitoredProject.query.get_or_404(id)
    # 移除项目的定时任务
    remove_project_job(project.id)
    # 先删除所有关联的日志记录
    from app.models import Log
    Log.query.filter_by(project_id=id).delete()
    # 然后删除项目
    db.session.delete(project)
    db.session.commit()
    return jsonify({'message': '项目已删除'})

def project_to_dict(p):
    """
    将MonitoredProject对象转换为字典以便JSON序列化
    
    参数：
        p (MonitoredProject)：项目对象
    
    返回：
        dict：包含项目信息的字典
    """
    return {
        'id': p.id,
        'name': p.name,
        'repo_url': p.repo_url,
        'interval_hours': p.interval_hours,
        'recipient_email': p.recipient_email,
        'is_enabled': p.is_enabled,
        'notify_on_update': p.notify_on_update,
        'include_changelog': p.include_changelog,
        'translate_changelog': p.translate_changelog,
        'translation_language': p.translation_language,
        'summarize_changelog': p.summarize_changelog,
        'ai_provider_id': p.ai_provider_id,
        'translation_prompt': p.translation_prompt,
        'summary_prompt': p.summary_prompt,
        'html_generator_ai_provider_id': p.html_generator_ai_provider_id,
        'html_generation_prompt': p.html_generation_prompt,
        'generate_html_email': p.generate_html_email,
        'last_commit_sha': p.last_commit_sha,
        'last_check_status': p.last_check_status,
        'last_check_time': p.last_check_time.isoformat() if p.last_check_time else None
    }
