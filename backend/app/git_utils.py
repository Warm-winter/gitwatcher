"""
Git工具模块

该模块提供了与Git仓库交互的核心功能，主要包括：
1. 获取仓库最新提交的SHA值
2. 生成两个提交之间的变更日志

依赖模块：
- os: 用于环境变量和文件路径操作
- subprocess: 用于执行Git命令
- logging: 用于日志记录
- tempfile: 用于创建临时目录
- shutil: 用于清理临时目录
"""
import os
import subprocess
import logging
import tempfile
import shutil

# 配置日志记录
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

def get_git_executable():
    """获取Git可执行文件路径"""
    try:
        # 使用which命令获取Git路径
        result = subprocess.run(['which', 'git'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and result.stdout.strip():
            git_path = result.stdout.strip()
            if os.path.exists(git_path):
                logging.info(f"Found git executable at: {git_path}")
                return git_path
    except Exception as e:
        logging.error(f"Error finding git executable: {str(e)}")
    
    # 默认路径
    default_path = '/usr/bin/git'
    if os.path.exists(default_path):
        logging.info(f"Using default git executable: {default_path}")
        return default_path
    
    logging.error("Git executable not found")
    return None

# 设置Git可执行文件路径
GIT_EXECUTABLE = get_git_executable()


def get_latest_commit(repo_url):
    """
    获取Git仓库最新HEAD提交的SHA值
    
    参数：
        repo_url (str): Git仓库的URL地址
    
    返回：
        tuple: (commit_sha, status)
            - commit_sha (str): 最新提交的SHA值，如果获取失败则为None
            - status (str): 操作状态，"Success"表示成功，"Error"表示失败，"Timeout"表示超时
    """
    # 构造Git命令：获取远程仓库HEAD的最新提交
    command = [GIT_EXECUTABLE, "ls-remote", repo_url, "HEAD"]
    try:
        # 执行Git命令，超时时间为60秒
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60,
            env=os.environ
        )
        
        # 检查命令执行结果
        if result.returncode != 0:
            logging.error(f"❌ 仓库 {repo_url} ls-remote 命令执行失败: {result.stderr.strip()}")
            return None, "Error"
        
        # 解析命令输出，提取提交SHA值
        output = result.stdout.strip()
        commit_info = output.split()
        commit_sha = commit_info[0] if commit_info else None
        return (commit_sha, "Success")
    
    except subprocess.TimeoutExpired:
        # 处理超时情况
        logging.error(f"❌ 仓库 {repo_url} ls-remote 超时（120秒）")
        return None, "Timeout"
    
    except Exception as e:
        # 处理其他异常情况
        logging.error(f"❌ 仓库 {repo_url} ls-remote 检查失败: {str(e)}", exc_info=True)
        return None, "Error"


def get_changelog(repo_url, old_commit, new_commit):
    """
    获取两个提交之间的格式化变更日志
    
    参数：
        repo_url (str): Git仓库的URL地址
        old_commit (str): 旧提交的SHA值
        new_commit (str): 新提交的SHA值
    
    返回：
        str: 格式化的变更日志，如果获取失败则为None
    """
    # 创建临时目录用于存储仓库数据
    temp_dir = tempfile.mkdtemp()
    
    try:
        logging.info(f"克隆仓库 {repo_url} 到临时目录 {temp_dir}")
        
        # 构造克隆命令：使用--bare参数创建裸仓库，仅包含Git历史数据
        clone_command = [GIT_EXECUTABLE, "clone", "--bare", repo_url, temp_dir]
        clone_result = subprocess.run(
            clone_command,
            capture_output=True,
            text=True,
            timeout=300  # 克隆超时时间为300秒
        )
        
        # 检查克隆结果
        if clone_result.returncode != 0:
            logging.error(f"❌ 克隆仓库 {repo_url} 失败: {clone_result.stderr.strip()}")
            return None
        
        # 构造日志命令：获取两个提交之间的格式化日志
        log_command = [
            GIT_EXECUTABLE,
            "--git-dir", temp_dir,  # 指定Git仓库目录
            "log",
            "--pretty=format:%h - %an, %ar : %s",  # 格式化输出：短SHA - 作者，相对时间 : 提交信息
            f"{old_commit}..{new_commit}"  # 提交范围
        ]
        
        # 执行日志命令，超时时间为60秒
        log_result = subprocess.run(
            log_command,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # 检查日志命令执行结果
        if log_result.returncode != 0:
            logging.error(f"❌ 获取日志失败 for {repo_url}: {log_result.stderr.strip()}")
            return None
            
        # 返回格式化的变更日志
        return log_result.stdout.strip()
    
    except subprocess.TimeoutExpired:
        # 处理超时情况
        logging.error(f"❌ 操作仓库 {repo_url} 超时")
        return None
    
    except Exception as e:
        # 处理其他异常情况
        logging.error(f"❌ 处理仓库 {repo_url} 时发生未知错误: {str(e)}", exc_info=True)
        return None
    
    finally:
        # 无论成功与否，都清理临时目录
        logging.info(f"清理临时目录 {temp_dir}")
        shutil.rmtree(temp_dir, ignore_errors=True)
