"""
邮件发送工具模块

该模块提供了完整的邮件发送功能，支持纯文本和HTML格式邮件，
并实现了发送失败自动重试机制。主要功能包括：
1. 从数据库获取SMTP配置
2. 支持SSL/TLS加密连接
3. 自动重试机制（默认5次，每次间隔1小时）
4. 支持依赖和不依赖Flask应用上下文的两种调用方式
"""
import smtplib
import ssl
import time
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.header import Header
from email.utils import formataddr
from app.models import SystemSetting
from app import db
import logging

# 初始化日志记录器
logger = logging.getLogger(__name__)


def get_smtp_settings():
    """
    从数据库获取SMTP配置（依赖Flask应用上下文）
    
    返回：
        dict: 包含SMTP配置的字典，键值包括：
             - SMTP_SERVER: SMTP服务器地址
             - SMTP_PORT: SMTP服务器端口（整数）
             - SMTP_USERNAME: SMTP用户名
             - SMTP_PASSWORD: SMTP密码
             - SMTP_USE_TLS: 是否使用TLS加密（布尔值）
             - SMTP_USE_SSL: 是否使用SSL加密（布尔值）
    """
    settings = {}
    # 需要获取的SMTP配置键列表
    config_keys = ['SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME', 'SMTP_PASSWORD', 'SMTP_USE_TLS', 'SMTP_USE_SSL']
    
    # 从数据库查询所有配置项
    for key in config_keys:
        setting = SystemSetting.query.filter_by(key=key).first()
        if setting:
            settings[key] = setting.value
    
    # 处理端口配置，转换为整数类型
    if 'SMTP_PORT' in settings:
        try:
            settings['SMTP_PORT'] = int(settings['SMTP_PORT'])
        except ValueError:
            # 端口转换失败时使用默认值587
            settings['SMTP_PORT'] = 587
    
    # 处理TLS配置，转换为布尔值
    if 'SMTP_USE_TLS' in settings:
        settings['SMTP_USE_TLS'] = settings['SMTP_USE_TLS'].lower() in ('true', '1', 'yes', 'on')
    else:
        # 默认启用TLS
        settings['SMTP_USE_TLS'] = True
    
    # 处理SSL配置，转换为布尔值
    if 'SMTP_USE_SSL' in settings:
        settings['SMTP_USE_SSL'] = settings['SMTP_USE_SSL'].lower() in ('true', '1', 'yes', 'on')
    else:
        # 默认不启用SSL
        settings['SMTP_USE_SSL'] = False
    
    return settings


def get_smtp_settings_direct(db_session):
    """
    直接从数据库会话获取SMTP配置（不依赖Flask应用上下文）
    
    参数：
        db_session: 数据库会话对象
    
    返回：
        dict: 包含SMTP配置的字典，结构同get_smtp_settings()
    """
    settings = {}
    # 需要获取的SMTP配置键列表
    config_keys = ['SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME', 'SMTP_PASSWORD', 'SMTP_USE_TLS', 'SMTP_USE_SSL']
    
    # 从数据库会话查询所有配置项
    for key in config_keys:
        setting = db_session.query(SystemSetting).filter_by(key=key).first()
        if setting:
            settings[key] = setting.value
    
    # 处理端口配置，转换为整数类型
    if 'SMTP_PORT' in settings:
        try:
            settings['SMTP_PORT'] = int(settings['SMTP_PORT'])
        except ValueError:
            # 端口转换失败时使用默认值587
            settings['SMTP_PORT'] = 587
    
    # 处理TLS配置，转换为布尔值
    if 'SMTP_USE_TLS' in settings:
        settings['SMTP_USE_TLS'] = settings['SMTP_USE_TLS'].lower() in ('true', '1', 'yes', 'on')
    else:
        # 默认启用TLS
        settings['SMTP_USE_TLS'] = True
    
    # 处理SSL配置，转换为布尔值
    if 'SMTP_USE_SSL' in settings:
        settings['SMTP_USE_SSL'] = settings['SMTP_USE_SSL'].lower() in ('true', '1', 'yes', 'on')
    else:
        # 默认不启用SSL
        settings['SMTP_USE_SSL'] = False
    
    return settings


def send_email(subject, body, recipient, html_body=None, max_retries=5, retry_interval=3600):
    """
    发送邮件（依赖Flask应用上下文），支持重试机制
    
    参数：
        subject (str): 邮件主题
        body (str): 纯文本邮件正文
        recipient (str): 收件人邮箱地址
        html_body (str, optional): HTML格式邮件正文，默认为None
        max_retries (int, optional): 最大重试次数，默认为5次
        retry_interval (int, optional): 重试间隔（秒），默认为3600秒（1小时）
    
    返回：
        bool: 发送成功返回True，否则返回False
    """
    retries = 0
    # 重试循环，最多尝试max_retries+1次（包括首次尝试）
    while retries <= max_retries:
        try:
            # 获取SMTP配置
            smtp_settings = get_smtp_settings()
            
            # 检查必要的SMTP配置是否齐全
            required_settings = ['SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME', 'SMTP_PASSWORD']
            for setting in required_settings:
                if setting not in smtp_settings or not smtp_settings[setting]:
                    logger.error(f"缺少必要的SMTP配置: {setting}")
                    return False
            
            # 解析SMTP配置
            smtp_server = smtp_settings['SMTP_SERVER']
            smtp_port = smtp_settings['SMTP_PORT']
            username = smtp_settings['SMTP_USERNAME']
            password = smtp_settings['SMTP_PASSWORD']
            use_tls = smtp_settings['SMTP_USE_TLS']
            use_ssl = smtp_settings['SMTP_USE_SSL']
            
            # 创建邮件对象
            if html_body:
                # 如果提供了HTML内容，创建多部分邮件
                msg = MIMEMultipart('related')
                
                # 创建替代部分，包含纯文本和HTML
                alternative_part = MIMEMultipart('alternative')
                msg.attach(alternative_part)
                
                # 附加纯文本部分
                plain_part = MIMEText(body, 'plain', 'utf-8')
                alternative_part.attach(plain_part)
                
                # 附加HTML部分
                html_part = MIMEText(html_body, 'html', 'utf-8')
                alternative_part.attach(html_part)
                
                # 尝试添加内嵌头像
                try:
                    avatar_path = '/home/ubuntu/gitwatcher/frontend/public/Gitwatcher.jpg'
                    if os.path.exists(avatar_path):
                        with open(avatar_path, 'rb') as img_file:
                            img = MIMEImage(img_file.read())
                            img.add_header('Content-ID', '<gitwatcher_avatar>')
                            img.add_header('Content-Disposition', 'inline', filename='Gitwatcher.jpg')
                            msg.attach(img)
                except Exception as e:
                    logger.warning(f"添加头像失败: {str(e)}")
            else:
                # 否则，只创建纯文本邮件
                msg = MIMEText(body, 'plain', 'utf-8')

            # 设置邮件头
            msg['Subject'] = Header(subject, 'utf-8')
            msg['From'] = formataddr(('GitWatcher', username))
            msg['To'] = recipient
            
            # 连接SMTP服务器并发送邮件
            if use_ssl:
                # 使用SSL加密连接
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context, timeout=30)
            else:
                # 使用普通连接，根据配置决定是否启用TLS
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                if use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
            
            # 登录SMTP服务器
            server.login(username, password)
            # 发送邮件
            server.send_message(msg)
            # 关闭连接
            server.quit()
            
            logger.info(f"邮件发送成功: {recipient}")
            return True
            
        except Exception as e:
            # 捕获所有异常，进行重试处理
            if retries < max_retries:
                # 还有重试机会，增加重试计数并等待
                retries += 1
                logger.error(f"邮件发送失败（第{retries}次重试）: {str(e)}", exc_info=True)
                logger.info(f"将在{retry_interval}秒后重试发送邮件到: {recipient}")
                time.sleep(retry_interval)
            else:
                # 已达最大重试次数，记录错误并返回失败
                logger.error(f"邮件发送失败（已达最大重试次数）: {str(e)}", exc_info=True)
                return False


def send_email_direct(db_session, subject, body, recipient, html_body=None, max_retries=5, retry_interval=3600):
    """
    直接发送邮件（不依赖Flask应用上下文），支持重试机制
    
    参数：
        db_session: 数据库会话对象
        subject (str): 邮件主题
        body (str): 纯文本邮件正文
        recipient (str): 收件人邮箱地址
        html_body (str, optional): HTML格式邮件正文，默认为None
        max_retries (int, optional): 最大重试次数，默认为5次
        retry_interval (int, optional): 重试间隔（秒），默认为3600秒（1小时）
    
    返回：
        bool: 发送成功返回True，否则返回False
    """
    import os  # 确保在这个函数中也能访问os模块
    retries = 0
    # 重试循环，最多尝试max_retries+1次（包括首次尝试）
    while retries <= max_retries:
        try:
            # 直接从数据库会话获取SMTP配置
            smtp_settings = get_smtp_settings_direct(db_session)
            
            # 检查必要的SMTP配置是否齐全
            required_settings = ['SMTP_SERVER', 'SMTP_PORT', 'SMTP_USERNAME', 'SMTP_PASSWORD']
            for setting in required_settings:
                if setting not in smtp_settings or not smtp_settings[setting]:
                    logger.error(f"缺少必要的SMTP配置: {setting}")
                    return False
            
            # 解析SMTP配置
            smtp_server = smtp_settings['SMTP_SERVER']
            smtp_port = smtp_settings['SMTP_PORT']
            username = smtp_settings['SMTP_USERNAME']
            password = smtp_settings['SMTP_PASSWORD']
            use_tls = smtp_settings['SMTP_USE_TLS']
            use_ssl = smtp_settings['SMTP_USE_SSL']
            
            # 创建邮件对象
            if html_body:
                # 如果提供了HTML内容，创建多部分邮件
                msg = MIMEMultipart('related')
                
                # 创建替代部分，包含纯文本和HTML
                alternative_part = MIMEMultipart('alternative')
                msg.attach(alternative_part)
                
                # 附加纯文本部分
                plain_part = MIMEText(body, 'plain', 'utf-8')
                alternative_part.attach(plain_part)
                
                # 附加HTML部分
                html_part = MIMEText(html_body, 'html', 'utf-8')
                alternative_part.attach(html_part)
                
                # 尝试添加内嵌头像
                try:
                    avatar_path = '/home/ubuntu/gitwatcher/frontend/public/Gitwatcher.jpg'
                    if os.path.exists(avatar_path):
                        with open(avatar_path, 'rb') as img_file:
                            img = MIMEImage(img_file.read())
                            img.add_header('Content-ID', '<gitwatcher_avatar>')
                            img.add_header('Content-Disposition', 'inline', filename='Gitwatcher.jpg')
                            msg.attach(img)
                except Exception as e:
                    logger.warning(f"添加头像失败: {str(e)}")
            else:
                # 否则，只创建纯文本邮件
                msg = MIMEText(body, 'plain', 'utf-8')

            # 设置邮件头
            msg['Subject'] = Header(subject, 'utf-8')
            msg['From'] = formataddr(('GitWatcher', username))
            msg['To'] = recipient
            
            # 连接SMTP服务器并发送邮件
            if use_ssl:
                # 使用SSL加密连接
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context, timeout=30)
            else:
                # 使用普通连接，根据配置决定是否启用TLS
                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                if use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
            
            # 登录SMTP服务器
            server.login(username, password)
            # 发送邮件
            server.send_message(msg)
            # 关闭连接
            server.quit()
            
            logger.info(f"邮件发送成功: {recipient}")
            return True
            
        except Exception as e:
            # 捕获所有异常，进行重试处理
            if retries < max_retries:
                # 还有重试机会，增加重试计数并等待
                retries += 1
                logger.error(f"邮件发送失败（第{retries}次重试）: {str(e)}", exc_info=True)
                logger.info(f"将在{retry_interval}秒后重试发送邮件到: {recipient}")
                time.sleep(retry_interval)
            else:
                # 已达最大重试次数，记录错误并返回失败
                logger.error(f"邮件发送失败（已达最大重试次数）: {str(e)}", exc_info=True)
                return False
