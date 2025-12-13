"""
AI服务提供商API模块

该模块提供了AI服务提供商的所有API接口，包括：
1. 创建AI服务提供商
2. 获取AI服务提供商列表
3. 更新AI服务提供商信息
4. 删除AI服务提供商
5. 显示AI服务提供商的API密钥
6. 测试AI服务提供商连接

依赖模块：
- requests：用于发送HTTP请求，测试AI服务连接
- logging：用于日志记录
- flask：用于创建蓝图和处理HTTP请求
- token_required：认证装饰器，用于保护API路由
- AIProvider：AI服务提供商模型，用于数据库操作
"""

import requests
import logging
from flask import Blueprint, request, jsonify
from app.models import db, AIProvider
from app.api.auth import token_required

# 创建AI服务提供商API蓝图
bp = Blueprint('ai_providers', __name__, url_prefix='/ai-providers')

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@bp.route('', methods=['POST'])
@token_required
def create_provider():
    """
    创建AI服务提供商
    
    请求方法：POST
    请求路径：/ai-providers
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "name": "提供商名称",
            "api_base": "API基础URL",
            "api_key": "API密钥",
            "model_name": "AI模型名称"
        }
    
    返回：
        创建的AI服务提供商信息
    """
    data = request.get_json()
    provider = AIProvider(
        name=data['name'],
        api_base=data['api_base'],
        api_key=data['api_key'],
        model_name=data['model_name']
    )
    db.session.add(provider)
    db.session.commit()
    return jsonify(provider_to_dict(provider)), 201

@bp.route('', methods=['GET'])
@token_required
def get_providers():
    """
    获取所有AI服务提供商列表
    
    请求方法：GET
    请求路径：/ai-providers
    认证要求：需要有效的JWT令牌
    
    返回：
        AI服务提供商列表
    """
    providers = AIProvider.query.all()
    return jsonify([provider_to_dict(p) for p in providers])

@bp.route('/<int:id>', methods=['PUT'])
@token_required
def update_provider(id):
    """
    更新AI服务提供商信息
    
    请求方法：PUT
    请求路径：/ai-providers/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：AI服务提供商ID
    请求体：
        {
            "name": "提供商名称（可选）",
            "api_base": "API基础URL（可选）",
            "api_key": "API密钥（可选）",
            "model_name": "AI模型名称（可选）"
        }
    
    返回：
        更新后的AI服务提供商信息
    """
    provider = AIProvider.query.get_or_404(id)
    data = request.get_json()
    provider.name = data.get('name', provider.name)
    provider.api_base = data.get('api_base', provider.api_base)
    
    # 只有当API密钥不是星号时才更新密钥
    api_key = data.get('api_key')
    if api_key and api_key != '********':
        provider.api_key = api_key
    
    provider.model_name = data.get('model_name', provider.model_name)
    db.session.commit()
    return jsonify(provider_to_dict(provider))

@bp.route('/<int:id>', methods=['DELETE'])
@token_required
def delete_provider(id):
    """
    删除AI服务提供商
    
    请求方法：DELETE
    请求路径：/ai-providers/{id}
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：AI服务提供商ID
    
    返回：
        删除结果
    """
    provider = AIProvider.query.get_or_404(id)
    db.session.delete(provider)
    db.session.commit()
    return jsonify({'message': 'AI服务提供商已删除'})

@bp.route('/<int:id>/reveal-key', methods=['GET'])
@token_required
def reveal_provider_key(id):
    """
    获取包含实际API密钥的提供商信息
    
    请求方法：GET
    请求路径：/ai-providers/{id}/reveal-key
    认证要求：需要有效的JWT令牌
    参数：
        id (int)：AI服务提供商ID
    
    返回：
        包含真实API密钥的AI服务提供商信息
    """
    provider = AIProvider.query.get_or_404(id)
    return jsonify(provider_to_dict(provider, reveal_key=True))

def provider_to_dict(p, reveal_key=False):
    """
    将AIProvider对象转换为字典以便JSON序列化
    
    参数：
        p (AIProvider)：AI服务提供商对象
        reveal_key (bool)：是否返回真实API密钥，默认为False
    
    返回：
        dict：包含AI服务提供商信息的字典
    """
    return {
        'id': p.id,
        'name': p.name,
        'api_base': p.api_base,
        'api_key': p.api_key if reveal_key else '********',  # 根据参数决定是否返回真实密钥
        'model_name': p.model_name,
        'has_api_key': bool(p.api_key)  # 标识是否存在密钥
    }

@bp.route('/test', methods=['POST'])
@token_required
def test_provider_connection():
    """
    测试AI服务提供商连接
    
    请求方法：POST
    请求路径：/ai-providers/test
    认证要求：需要有效的JWT令牌
    请求体：
        {
            "api_base": "API基础URL",
            "api_key": "API密钥",
            "model_name": "AI模型名称"
        }
    
    返回：
        测试结果
    """
    try:
        data = request.get_json()
        
        # 获取必要的参数
        api_base = data.get('api_base')
        api_key = data.get('api_key')
        model_name = data.get('model_name')
        
        if not all([api_base, api_key, model_name]):
            return jsonify({
                'success': False, 
                'message': '缺少必要的参数'
            }), 400
        
        # 构造测试请求头
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        # 处理API基础URL，确保以/结尾
        if not api_base.endswith('/'):
            api_base += '/'
            
        # 构造测试消息URL
        test_url = f"{api_base}chat/completions"
        
        # 构造测试消息
        test_payload = {
            "model": model_name,
            "messages": [
                {
                    "role": "user",
                    "content": "Hello, this is a test message. Please respond with 'Test successful' in English."
                }
            ],
            "max_tokens": 10,
            "temperature": 0.7
        }
        
        # 发送测试请求
        logger.info(f"正在测试AI服务连接: {test_url}")
        response = requests.post(
            test_url,
            headers=headers,
            json=test_payload,
            timeout=30  # 30秒超时
        )
        
        # 检查响应
        if response.status_code == 200:
            return jsonify({
                'success': True,
                'message': '连接测试成功'
            })
        else:
            # 尝试解析错误响应
            try:
                error_data = response.json()
                error_message = error_data.get('error', {}).get('message', '未知错误')
            except:
                error_message = response.text[:200]  # 限制错误消息长度
                
            return jsonify({
                'success': False,
                'message': f'连接测试失败: {error_message}'
            }), response.status_code
            
    except requests.exceptions.Timeout:
        return jsonify({
            'success': False,
            'message': '连接超时，请检查网络连接和API地址'
        }), 408
    except requests.exceptions.ConnectionError:
        return jsonify({
            'success': False,
            'message': '连接错误，请检查API地址是否正确'
        }), 400
    except Exception as e:
        logger.error(f"测试连接错误: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'测试过程中发生错误: {str(e)}'
        }), 500
