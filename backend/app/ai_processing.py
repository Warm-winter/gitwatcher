"""
AI处理模块

该模块提供了与AI服务交互的核心功能，主要包括：
1. 调用AI服务进行文本翻译
2. 调用AI服务进行文本总结
3. 调用AI服务生成HTML邮件

依赖模块：
- logging: 用于日志记录
- requests: 用于发送HTTP请求
- AIProvider: 数据库模型，用于获取AI服务配置
"""
import logging
import requests
from app.models import AIProvider


def _call_ai_provider(provider_id, prompt, timeout=120):
    """
    调用指定的AI服务提供商（私有函数）
    
    参数：
        provider_id (int): AI服务提供商的ID
        prompt (str): 发送给AI的提示词
        timeout (int, optional): 请求超时时间（秒），默认为120秒
    
    返回：
        str: AI模型的响应文本，如果失败则返回None
    """
    # 根据ID获取AI服务提供商配置
    provider = AIProvider.query.get(provider_id)
    if not provider:
        logging.error(f"❌ 未找到ID为 {provider_id} 的AI服务提供商")
        return None

    # 构造API请求头
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {provider.api_key}"  # 使用Bearer认证
    }
    
    # 构造API请求数据
    data = {
        "model": provider.model_name,  # AI模型名称
        "messages": [{"role": "user", "content": prompt}]  # 对话消息格式
    }

    try:
        logging.info(f"🚀 正在调用AI服务提供商: {provider.name} ({provider.model_name})")
        
        # 构造完整的API URL（不再自动拼接v1）
        api_url = provider.api_base
        if not api_url.endswith('/'):
            api_url += '/'  # 确保URL以斜杠结尾
        api_url += 'chat/completions'  # 添加chat/completions端点
        
        # 发送POST请求到AI服务
        response = requests.post(api_url, headers=headers, json=data, timeout=timeout)
        response.raise_for_status()  # 如果HTTP状态码是4xx或5xx，则抛出异常
        
        # 解析AI服务响应
        result = response.json()
        # 正确处理choices列表结构，获取AI回复内容
        choices = result.get("choices", [])
        if choices and len(choices) > 0:
            content = choices[0].get("message", {}).get("content", "")
        else:
            content = ""
        
        # 检查AI响应是否为空
        if not content:
            logging.error(f"❌ AI服务 {provider.name} 返回的响应为空或格式错误")
            return None
            
        logging.info(f"✅ AI服务 {provider.name} 成功返回响应")
        return content.strip()  # 返回去除首尾空格的响应文本

    except requests.exceptions.Timeout:
        # 处理请求超时情况
        logging.error(f"❌ 调用AI服务 {provider.name} 超时，已超过 {timeout} 秒")
        return None
    except requests.exceptions.RequestException as e:
        # 处理HTTP请求异常
        logging.error(f"❌ 调用AI服务 {provider.name} 失败: {str(e)}", exc_info=True)
        return None
    except Exception as e:
        # 处理其他未知异常
        logging.error(f"❌ 调用AI服务 {provider.name} 时发生意外错误: {str(e)}", exc_info=True)
        return None


def translate_text(text, project):
    """
    使用AI服务翻译文本
    
    参数：
        text (str): 需要翻译的文本
        project (Project): 项目对象，包含AI服务配置和翻译提示词
    
    返回：
        str: 翻译后的文本，如果失败则返回None
    """
    # 检查项目是否配置了AI服务提供商
    if not project.ai_provider_id:
        logging.warning("⚠️ 项目未配置用于翻译的AI服务提供商")
        return None
    
    # 格式化翻译提示词，替换占位符
    prompt = project.translation_prompt.format(changelog=text)
    # 调用AI服务进行翻译
    return _call_ai_provider(project.ai_provider_id, prompt)


def summarize_text(text, project):
    """
    使用AI服务总结文本
    
    参数：
        text (str): 需要总结的文本
        project (Project): 项目对象，包含AI服务配置和总结提示词
    
    返回：
        str: 总结后的文本，如果失败则返回None
    """
    # 检查项目是否配置了AI服务提供商
    if not project.ai_provider_id:
        logging.warning("⚠️ 项目未配置用于总结的AI服务提供商")
        return None
        
    # 格式化总结提示词，替换占位符
    prompt = project.summary_prompt.format(changelog=text)
    # 调用AI服务进行总结
    return _call_ai_provider(project.ai_provider_id, prompt)


def generate_html_from_info(info, project):
    """
    使用AI服务根据信息生成HTML邮件
    
    参数：
        info (dict): 包含生成HTML所需信息的字典
        project (Project): 项目对象，包含HTML生成的AI服务配置和提示词
    
    返回：
        str: 生成的HTML内容，如果失败则返回None
    """
    # 检查项目是否配置了用于HTML生成的AI服务提供商
    if not project.html_generator_ai_provider_id:
        logging.warning("⚠️ 项目未配置用于HTML生成的AI服务提供商")
        return None
    
    # 格式化HTML生成提示词，替换占位符
    prompt = project.html_generation_prompt.format(**info)
    # 调用AI服务生成HTML
    return _call_ai_provider(project.html_generator_ai_provider_id, prompt)
