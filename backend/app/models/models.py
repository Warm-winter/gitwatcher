"""
数据模型定义文件

该文件包含了应用的所有数据库模型，定义了数据的结构和关系。主要模型包括：
1. SystemSetting：系统全局设置
2. User：用户信息
3. MonitoredProject：被监控的Git项目
4. AIProvider：AI服务提供商配置
5. Log：日志记录

依赖模块：
- werkzeug.security：用于密码哈希生成和验证
- datetime：用于处理时间相关字段
- db：Flask-SQLAlchemy实例，用于数据库操作
"""

from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app import db


class SystemSetting(db.Model):
    """
    系统全局设置模型
    
    用于存储系统级别的配置项，如SMTP服务器配置、应用设置等。
    
    属性：
        id (int)：主键ID
        key (str)：配置项键名，唯一标识
        value (str)：配置项值
    """
    id = db.Column(db.Integer, primary_key=True)  # 主键ID
    key = db.Column(db.String(64), unique=True, nullable=False)  # 配置项键名
    value = db.Column(db.Text, nullable=True)  # 配置项值


class User(db.Model):
    """
    用户模型
    
    用于存储系统用户信息，支持密码哈希和验证。
    
    属性：
        id (int)：主键ID
        username (str)：用户名，唯一
        password_hash (str)：密码哈希值
        avatar_url (str)：头像URL
    """
    id = db.Column(db.Integer, primary_key=True)  # 主键ID
    username = db.Column(db.String(64), unique=True, nullable=False)  # 用户名
    password_hash = db.Column(db.String(256))  # 密码哈希值
    avatar_url = db.Column(db.String(256), nullable=True)  # 头像URL

    def set_password(self, password):
        """
        设置用户密码，生成哈希值
        
        参数：
            password (str)：原始密码
        """
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        """
        验证用户密码
        
        参数：
            password (str)：待验证的密码
        
        返回：
            bool：密码正确返回True，否则返回False
        """
        return check_password_hash(self.password_hash, password)

    def to_dict(self, include_password=False):
        """
        将用户对象转换为字典格式
        
        参数：
            include_password (bool, optional)：是否包含密码哈希，默认为False
        
        返回：
            dict：包含用户信息的字典
        """
        data = {
            'id': self.id,
            'username': self.username,
            'avatar_url': self.avatar_url,
        }
        if include_password:
            data['password_hash'] = self.password_hash
        return data

    @staticmethod
    def from_dict(data):
        """
        从字典创建用户对象
        
        参数：
            data (dict)：包含用户信息的字典
        
        返回：
            User：创建的用户对象
        """
        user = User(
            id=data.get('id'),
            username=data['username'],
            avatar_url=data.get('avatar_url')
        )
        if 'password_hash' in data:
            user.password_hash = data['password_hash']
        return user

    def __repr__(self):
        """
        用户对象的字符串表示
        
        返回：
            str：用户对象的字符串表示
        """
        return f'<User {self.username}>'


class MonitoredProject(db.Model):
    """
    被监控项目模型
    
    用于存储被监控的Git项目信息，包括仓库URL、通知设置、AI处理配置等。
    
    属性：
        id (int)：主键ID
        name (str)：项目名称
        repo_url (str)：Git仓库URL
        recipient_email (str)：通知收件人邮箱
        is_enabled (bool)：是否启用监控
        last_check_time (datetime)：上次检查时间
        last_commit_sha (str)：上次检测到的提交SHA值
        interval_hours (int)：检查间隔（小时）
        last_check_status (str)：上次检查状态
        notify_on_update (bool)：是否在更新时通知
        include_changelog (bool)：通知中是否包含变更日志
        translate_changelog (bool)：是否翻译变更日志
        translation_language (str)：翻译目标语言
        summarize_changelog (bool)：是否总结变更日志
        ai_provider_id (int)：用于翻译和总结的AI服务提供商ID
        translation_prompt (str)：翻译提示词模板
        summary_prompt (str)：总结提示词模板
        generate_html_email (bool)：是否生成HTML格式邮件
        html_generator_ai_provider_id (int)：用于生成HTML的AI服务提供商ID
        html_generation_prompt (str)：HTML生成提示词模板
        last_check_failure_time (datetime)：上次检查失败时间
        retry_count (int)：重试次数
        is_retrying (bool)：是否正在重试
    """
    id = db.Column(db.Integer, primary_key=True)  # 主键ID
    name = db.Column(db.String(128), nullable=False)  # 项目名称
    repo_url = db.Column(db.String(256), nullable=False)  # Git仓库URL
    recipient_email = db.Column(db.String(128), nullable=False)  # 通知收件人邮箱
    is_enabled = db.Column(db.Boolean, default=True)  # 是否启用监控
    last_check_time = db.Column(db.DateTime, default=datetime.utcnow)  # 上次检查时间
    last_commit_sha = db.Column(db.String(256), default="")  # 上次检测到的提交SHA值
    interval_hours = db.Column(db.Integer, default=24)  # 检查间隔（小时）
    last_check_status = db.Column(db.String(64), nullable=True)  # 上次检查状态

    # 通知设置
    notify_on_update = db.Column(db.Boolean, default=True)  # 是否在更新时通知
    include_changelog = db.Column(db.Boolean, default=True)  # 通知中是否包含变更日志

    # AI翻译设置
    translate_changelog = db.Column(db.Boolean, default=False)  # 是否翻译变更日志
    translation_language = db.Column(db.String(64), default='中文')  # 翻译目标语言
    
    # AI总结设置
    summarize_changelog = db.Column(db.Boolean, default=False)  # 是否总结变更日志

    # 用于翻译和总结的AI服务提供商
    ai_provider_id = db.Column(db.Integer, db.ForeignKey('ai_provider.id'), nullable=True)  # AI服务提供商ID
    translation_prompt = db.Column(db.Text, nullable=True)  # 翻译提示词模板
    summary_prompt = db.Column(db.Text, nullable=True)  # 总结提示词模板

    # 用于生成HTML的AI服务提供商
    generate_html_email = db.Column(db.Boolean, default=False)  # 是否生成HTML格式邮件
    html_generator_ai_provider_id = db.Column(db.Integer, db.ForeignKey('ai_provider.id'), nullable=True)  # HTML生成AI服务提供商ID
    html_generation_prompt = db.Column(db.Text, nullable=True)  # HTML生成提示词模板

    # 重试机制相关字段
    last_check_failure_time = db.Column(db.DateTime, nullable=True)  # 上次检查失败时间
    retry_count = db.Column(db.Integer, default=0)  # 重试次数
    is_retrying = db.Column(db.Boolean, default=False)  # 是否正在重试
    is_cancelled = db.Column(db.Boolean, default=False)  # 是否被取消

    def to_dict(self):
        """
        将项目对象转换为字典格式
        
        返回：
            dict：包含项目信息的字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'repo_url': self.repo_url,
            'recipient_email': self.recipient_email,
            'is_enabled': self.is_enabled,
            'last_check_time': self.last_check_time.isoformat() if self.last_check_time else None,
            'last_commit_sha': self.last_commit_sha,
            'interval_hours': self.interval_hours,
            'last_check_status': self.last_check_status,
            'notify_on_update': self.notify_on_update,
            'include_changelog': self.include_changelog,
            'translate_changelog': self.translate_changelog,
            'translation_language': self.translation_language,
            'summarize_changelog': self.summarize_changelog,
            'ai_provider_id': self.ai_provider_id,
            'translation_prompt': self.translation_prompt,
            'summary_prompt': self.summary_prompt,
            'generate_html_email': self.generate_html_email,
            'html_generator_ai_provider_id': self.html_generator_ai_provider_id,
            'html_generation_prompt': self.html_generation_prompt,
            'last_check_failure_time': self.last_check_failure_time.isoformat() if self.last_check_failure_time else None,
            'retry_count': self.retry_count,
            'is_retrying': self.is_retrying,
            'is_cancelled': self.is_cancelled,
        }

    @staticmethod
    def from_dict(data):
        """
        从字典创建项目对象
        
        参数：
            data (dict)：包含项目信息的字典
        
        返回：
            MonitoredProject：创建的项目对象
        """
        return MonitoredProject(
            id=data.get('id'),
            name=data['name'],
            repo_url=data['repo_url'],
            recipient_email=data['recipient_email'],
            is_enabled=data.get('is_enabled', True),
            last_check_time=datetime.fromisoformat(data['last_check_time']) if data.get('last_check_time') else None,
            last_commit_sha=data.get('last_commit_sha'),
            interval_hours=data.get('interval_hours', 24),
            last_check_status=data.get('last_check_status'),
            notify_on_update=data.get('notify_on_update', True),
            include_changelog=data.get('include_changelog', True),
            translate_changelog=data.get('translate_changelog', False),
            translation_language=data.get('translation_language', '中文'),
            summarize_changelog=data.get('summarize_changelog', False),
            ai_provider_id=data.get('ai_provider_id'),
            translation_prompt=data.get('translation_prompt'),
            summary_prompt=data.get('summary_prompt'),
            generate_html_email=data.get('generate_html_email', False),
            html_generator_ai_provider_id=data.get('html_generator_ai_provider_id'),
            html_generation_prompt=data.get('html_generation_prompt'),
            last_check_failure_time=datetime.fromisoformat(data['last_check_failure_time']) if data.get('last_check_failure_time') else None,
            retry_count=data.get('retry_count', 0),
            is_retrying=data.get('is_retrying', False),
        )

    def __repr__(self):
        """
        项目对象的字符串表示
        
        返回：
            str：项目对象的字符串表示
        """
        return f'<MonitoredProject {self.name}>'


class AIProvider(db.Model):
    """
    AI服务提供商模型
    
    用于存储AI服务提供商的配置信息，如API地址、密钥、模型名称等。
    
    属性：
        id (int)：主键ID
        name (str)：提供商名称
        api_base (str)：API基础URL
        api_key (str)：API密钥
        model_name (str)：AI模型名称
    """
    id = db.Column(db.Integer, primary_key=True)  # 主键ID
    name = db.Column(db.String(128), nullable=False)  # 提供商名称
    api_base = db.Column(db.String(256), nullable=False)  # API基础URL
    api_key = db.Column(db.String(256), nullable=False)  # API密钥
    model_name = db.Column(db.String(128), nullable=False)  # AI模型名称

    def to_dict(self):
        """
        将AI服务提供商对象转换为字典格式
        
        返回：
            dict：包含AI服务提供商信息的字典
        """
        return {
            'id': self.id,
            'name': self.name,
            'api_base': self.api_base,
            'api_key': self.api_key,
            'model_name': self.model_name,
        }

    @staticmethod
    def from_dict(data):
        """
        从字典创建AI服务提供商对象
        
        参数：
            data (dict)：包含AI服务提供商信息的字典
        
        返回：
            AIProvider：创建的AI服务提供商对象
        """
        return AIProvider(
            id=data.get('id'),
            name=data['name'],
            api_base=data['api_base'],
            api_key=data['api_key'],
            model_name=data['model_name'],
        )
    
    def __repr__(self):
        """
        AI服务提供商对象的字符串表示
        
        返回：
            str：AI服务提供商对象的字符串表示
        """
        return f'<AIProvider {self.name}>'


class Log(db.Model):
    """
    日志模型
    
    用于记录项目检查、通知发送、AI处理等操作的日志信息。
    
    属性：
        id (int)：主键ID
        project_id (int)：关联的项目ID
        commit_hash (str)：提交SHA值
        commit_message (str)：提交信息
        commit_time (datetime)：提交时间
        timestamp (datetime)：日志记录时间
        status (str)：操作状态，如success、error
        details (str)：详细日志信息
        email_sent_time (datetime)：邮件发送时间
        ai_call_records (str)：AI调用记录
        smtp_call_time (datetime)：SMTP调用时间
        email_content (str)：邮件内容摘要
        error_details (str)：错误详细信息
    """
    id = db.Column(db.Integer, primary_key=True)  # 主键ID
    project_id = db.Column(db.Integer, db.ForeignKey('monitored_project.id'), nullable=False)  # 关联的项目ID
    commit_hash = db.Column(db.String(256), nullable=True)  # 提交SHA值
    commit_message = db.Column(db.Text, nullable=True)  # 提交信息
    commit_time = db.Column(db.DateTime, nullable=True)  # 提交时间
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)  # 日志记录时间
    status = db.Column(db.String(64), nullable=False)  # 操作状态，如success、error
    details = db.Column(db.Text, nullable=True)  # 详细日志信息
    email_sent_time = db.Column(db.DateTime, nullable=True)  # 邮件发送时间
    
    # 详细信息字段
    ai_call_records = db.Column(db.Text, nullable=True)  # AI调用记录
    smtp_call_time = db.Column(db.DateTime, nullable=True)  # SMTP调用时间
    email_content = db.Column(db.Text, nullable=True)  # 邮件内容摘要
    error_details = db.Column(db.Text, nullable=True)  # 错误详细信息
    
    # 关联到MonitoredProject，建立双向关系
    project = db.relationship('MonitoredProject', backref=db.backref('logs', lazy=True))

    def to_dict(self):
        """
        将日志对象转换为字典格式
        
        返回：
            dict：包含日志信息的字典
        """
        return {
            'id': self.id,
            'project_id': self.project_id,
            'commit_hash': self.commit_hash,
            'commit_message': self.commit_message,
            'commit_time': self.commit_time.isoformat() if self.commit_time else None,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'status': self.status,
            'details': self.details,
            'email_sent_time': self.email_sent_time.isoformat() if self.email_sent_time else None,
            'ai_call_records': self.ai_call_records,
            'smtp_call_time': self.smtp_call_time.isoformat() if self.smtp_call_time else None,
            'email_content': self.email_content,
            'error_details': self.error_details,
        }

    @staticmethod
    def from_dict(data):
        """
        从字典创建日志对象
        
        参数：
            data (dict)：包含日志信息的字典
        
        返回：
            Log：创建的日志对象
        """
        return Log(
            id=data.get('id'),
            project_id=data['project_id'],
            commit_hash=data.get('commit_hash'),
            commit_message=data.get('commit_message'),
            commit_time=datetime.fromisoformat(data['commit_time']) if data.get('commit_time') else None,
            timestamp=datetime.fromisoformat(data['timestamp']) if data.get('timestamp') else datetime.utcnow(),
            status=data['status'],
            details=data.get('details'),
            email_sent_time=datetime.fromisoformat(data['email_sent_time']) if data.get('email_sent_time') else None,
            ai_call_records=data.get('ai_call_records'),
            smtp_call_time=datetime.fromisoformat(data['smtp_call_time']) if data.get('smtp_call_time') else None,
            email_content=data.get('email_content'),
            error_details=data.get('error_details'),
        )
    
    def __repr__(self):
        """
        日志对象的字符串表示
        
        返回：
            str：日志对象的字符串表示
        """
        return f'<Log {self.commit_hash[:8] if self.commit_hash else "NoHash"}>'
