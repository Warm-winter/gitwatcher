# backend/app/__init__.py
# Flask应用初始化文件，定义应用工厂和全局扩展

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy  # 数据库ORM
from flask_migrate import Migrate  # 数据库迁移工具
from flask_login import LoginManager  # 用户登录管理
from flask_cors import CORS  # 跨域资源共享
from flask_apscheduler import APScheduler  # 定时任务调度
from concurrent.futures import ThreadPoolExecutor  # 线程池，用于异步执行任务

from config import Config  # 导入配置类

# 初始化全局扩展实例
db = SQLAlchemy()  # 数据库实例
migrate = Migrate()  # 数据库迁移实例
login_manager = LoginManager()  # 登录管理实例
login_manager.login_view = 'api.login'  # 设置登录视图

scheduler = APScheduler()  # 定时任务调度器实例
executor = ThreadPoolExecutor(max_workers=10)  # 线程池，最大10个工作线程


def create_app(config_class=Config, start_scheduler=True):
    """
    创建并配置Flask应用实例（应用工厂模式）
    
    Args:
        config_class: 配置类，默认为Config
        start_scheduler: 是否启动定时任务调度器，默认为True
        
    Returns:
        Flask应用实例
    """
    app = Flask(__name__)
    app.config.from_object(config_class)  # 从配置类加载配置

    # 初始化扩展
    db.init_app(app)  # 初始化数据库
    migrate.init_app(app, db)  # 初始化数据库迁移
    login_manager.init_app(app)  # 初始化登录管理

    # 配置CORS，支持跨域请求和凭证
    CORS(app, supports_credentials=True)

    # 启动定时任务调度器
    if start_scheduler:
        scheduler.init_app(app)
        scheduler.start()
        
        # 添加每半小时检查重试项目的任务
        from .tasks import check_repo_updates  # 避免循环导入
        scheduler.add_job(
            id='retry_check_job',  # 任务ID
            func=check_repo_updates,  # 任务函数
            trigger='interval',  # 间隔触发
            minutes=30  # 每30分钟执行一次
        )

    # 导入任务模块，避免循环导入
    from .tasks import check_repo_updates

    # 注册API蓝图
    from .api import bp as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix='/api')  # 所有API路由前缀为/api

    # 添加静态文件服务路由，用于访问上传的头像
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        from flask import send_from_directory  # 避免循环导入
        # 构建上传目录路径
        upload_folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
        return send_from_directory(upload_folder, filename)  # 返回静态文件

    return app


def add_project_job(project_id, interval_hours):
    """
    为指定项目添加定时检查任务
    
    Args:
        project_id: 项目ID
        interval_hours: 检查间隔（小时）
    """
    from .tasks import check_single_project  # 避免循环导入
    job_id = f'project_{project_id}_check'  # 构建任务ID
    
    # 移除已存在的相同任务
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    
    # 添加新的定时任务
    scheduler.add_job(
        id=job_id,  # 任务ID
        func=check_single_project,  # 任务函数：检查单个项目
        trigger='interval',  # 间隔触发
        hours=interval_hours,  # 检查间隔（小时）
        args=[project_id]  # 传递项目ID作为参数
    )


def remove_project_job(project_id):
    """
    移除指定项目的定时检查任务
    
    Args:
        project_id: 项目ID
    """
    job_id = f'project_{project_id}_check'  # 构建任务ID
    # 如果任务存在，则移除
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)


def update_project_job(project_id, interval_hours):
    """
    更新指定项目的定时检查任务
    
    Args:
        project_id: 项目ID
        interval_hours: 新的检查间隔（小时）
    """
    # 先移除旧任务，再添加新任务
    remove_project_job(project_id)
    add_project_job(project_id, interval_hours)
