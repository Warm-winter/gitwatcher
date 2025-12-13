"""
任务调度模块

该模块包含了应用的核心任务逻辑，主要功能包括：
1. 处理项目更新通知的完整流程
2. 检查单个项目的业务逻辑
3. 检查所有仓库更新的逻辑
4. 提供调度器调用的包装函数

依赖模块：
- logging：用于日志记录
- datetime：用于处理时间相关字段
- create_app：应用工厂函数
- executor：后台任务执行器
- 数据库模型：用于数据库操作
- email_utils：用于发送邮件
- git_utils：用于获取Git相关信息
- ai_processing：用于AI处理功能
"""

import logging
from datetime import datetime
from app import create_app, executor
from app.models import db, MonitoredProject, Log
from app.core.email_utils import send_email
from app.git_utils import get_latest_commit, get_changelog
from app.ai_processing import translate_text, summarize_text, generate_html_from_info

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)


def handle_update_notification(project_id, old_commit, new_commit):
    """
    在后台线程中处理项目更新通知的完整流程
    
    参数：
        project_id (int)：项目ID
        old_commit (str)：旧提交SHA值
        new_commit (str)：新提交SHA值
    """
    app = create_app(start_scheduler=False)
    with app.app_context():
        project = MonitoredProject.query.get(project_id)
        if not project:
            logging.error(f"项目ID {project_id} 在 handle_update_notification 中未找到。")
            return

        try:
            # 1. 获取Changelog
            changelog = get_changelog(project.repo_url, old_commit, new_commit)
            
            # 2. 初始化变量
            translated_changelog = changelog or ""
            summary = ""
            ai_failed = False
            html_generation_failed = False
            clone_failed = False
            
            # 3. 检查是否克隆失败
            if changelog is None:
                # 克隆失败，设置标志
                clone_failed = True
                logging.warning(f"仓库 {project.name} 克隆失败，将发送降级通知")
                
                # 即使克隆失败也要发送基本通知邮件
                subject = f"[GitWatcher] 项目 {project.name} 有新的提交"
                body = f"""
项目名称: {project.name}
仓库地址: {project.repo_url}
旧提交哈希: {old_commit[:7] if old_commit else 'N/A'}
新提交哈希: {new_commit[:7] if new_commit else 'N/A'}
更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

⚠️ 注意：检测到新提交，但由于网络问题无法获取详细更新日志。
请及时查看仓库了解更新内容。
"""
                
                # 发送基本通知邮件
                success = send_email(subject, body, project.recipient_email)
                if not success:
                    raise Exception("邮件发送失败，请检查邮件服务器配置和网络。")
                
                # 发送警告邮件说明克隆失败情况
                warning_subject = f"[GitWatcher] 仓库克隆失败警告 - 项目 {project.name}"
                warning_body = f"""
检测到仓库克隆失败，项目 {project.name} 的更新通知已降级处理。

故障详情：
- 项目名称: {project.name}
- 仓库地址: {project.repo_url}
- 故障时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 故障类型: 仓库克隆失败（网络连接问题）

请检查：
1. 网络连接状态
2. 防火墙设置
3. GitHub访问权限

系统将继续监控项目更新，但建议尽快解决此问题以获得完整的更新日志功能。
"""
                warning_success = send_email(warning_subject, warning_body, project.recipient_email)
                if not warning_success:
                    logging.error(f"❌ 仓库克隆失败警告邮件发送失败。")
                
                # 记录日志
                logging.info(f"📧 项目 {project.name} 的降级更新通知邮件已成功发送。")
                log_details = "更新通知邮件已成功发送（仓库克隆失败，已降级处理）。"
                
                # 记录详细信息
                log = Log(
                    project_id=project.id, 
                    timestamp=datetime.utcnow(), 
                    status="success", 
                    details=log_details, 
                    commit_hash=new_commit, 
                    commit_time=datetime.utcnow(),
                    email_sent_time=datetime.utcnow(),
                    email_content=body[:500] + "..." if len(body) > 500 else body
                )
                db.session.add(log)
                db.session.commit()
                return  # 完成降级处理，直接返回
            
            # 4. AI处理（仅在克隆成功时进行）
            if project.translate_changelog:
                translated_changelog = translate_text(changelog, project)
                if not translated_changelog:
                    logging.warning("AI翻译失败，将使用原始changelog")
                    translated_changelog = changelog
                    ai_failed = True

            if project.summarize_changelog:
                summary = summarize_text(translated_changelog, project)
                if not summary:
                    logging.warning("AI总结失败，将不包含总结内容")
                    summary = ""
                    ai_failed = True

            # 5. 构造邮件内容
            subject = f"[GitWatcher] 项目 {project.name} 有新的提交"
            body = f"""
项目名称: {project.name}
仓库地址: {project.repo_url}
旧提交哈希: {old_commit[:7] if old_commit else 'N/A'}
新提交哈希: {new_commit[:7] if new_commit else 'N/A'}
更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            if project.include_changelog:
                body += f"\n\n--- 更新日志 ---\n{translated_changelog}"
            if summary:
                body += f"\n\n--- AI总结 ---\n{summary}"
            
            # 如果AI功能失败，添加提醒信息
            if ai_failed:
                body += f"\n\n⚠️ 注意：AI功能出现故障，部分内容可能未经过AI处理。"

            html_body = None
            if project.generate_html_email:
                info = {
                    "repo_name": project.name,
                    "update_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "changelog": translated_changelog,
                    "summary": summary,
                    "repo_url": project.repo_url
                }
                html_body = generate_html_from_info(info, project)
                if not html_body:
                    logging.warning("HTML邮件生成失败，将发送纯文本邮件。")
                    html_generation_failed = True
                    # 添加HTML生成失败的提醒信息
                    body += f"\n\n⚠️ 注意：AI功能出现故障，无法生成HTML格式邮件。"

            # 6. 发送邮件
            success = send_email(subject, body, project.recipient_email, html_body=html_body)
            if not success:
                raise Exception("邮件发送失败，请检查邮件服务器配置和网络。")

            logging.info(f"📧 项目 {project.name} 的更新通知邮件已成功发送。")
            # 如果AI功能失败，记录警告日志
            if ai_failed or html_generation_failed:
                logging.warning(f"⚠️ 项目 {project.name} 的AI功能出现故障，已降级处理。")
                log_details = "更新通知邮件已成功发送（AI功能故障，已降级处理）。"
            else:
                log_details = "更新通知邮件已成功发送。"
            
            # 记录详细信息
            ai_call_records = ""
            if project.translate_changelog or project.summarize_changelog or project.generate_html_email:
                ai_call_records = f"AI调用记录：翻译={'是' if project.translate_changelog else '否'}, 总结={'是' if project.summarize_changelog else '否'}, HTML生成={'是' if project.generate_html_email else '否'}"
            
            log = Log(
                project_id=project.id, 
                timestamp=datetime.utcnow(), 
                status="success", 
                details=log_details, 
                commit_hash=new_commit, 
                commit_time=datetime.utcnow(),  # 添加提交时间
                email_sent_time=datetime.utcnow(),
                ai_call_records=ai_call_records,
                smtp_call_time=datetime.utcnow(),
                email_content=body[:500] + "..." if len(body) > 500 else body  # 只保存前500个字符
            )
            db.session.add(log)
            db.session.commit()
            
            # 如果AI功能失败（包括HTML生成失败），发送故障提醒邮件给管理员
            if ai_failed or html_generation_failed:
                # 确定故障类型
                if ai_failed and html_generation_failed:
                    failure_type = "AI翻译/总结功能和HTML邮件生成功能均失败"
                elif ai_failed:
                    failure_type = "AI翻译/总结功能失败"
                else:
                    failure_type = "HTML邮件生成功能失败"
                    
                admin_subject = f"[GitWatcher] AI功能故障提醒 - 项目 {project.name}"
                admin_body = f"""
检测到AI功能出现故障，项目 {project.name} 的更新通知已降级处理。

故障详情：
- 项目名称: {project.name}
- 仓库地址: {project.repo_url}
- 故障时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 故障类型: {failure_type}

请及时检查AI服务配置和连接状态。
"""
                # 发送邮件给管理员（这里假设管理员邮箱与项目接收邮箱相同，实际应用中可能需要配置专门的管理员邮箱）
                admin_email = project.recipient_email
                admin_success = send_email(admin_subject, admin_body, admin_email)
                if not admin_success:
                    logging.error(f"❌ AI故障提醒邮件发送失败。")

        except Exception as e:
            error_message = f"处理项目 {project.name} 更新通知时失败: {str(e)}"
            logging.error(error_message, exc_info=True)
            log = Log(
                project_id=project.id, 
                timestamp=datetime.utcnow(), 
                status="error", 
                details=error_message, 
                commit_hash=new_commit,
                error_details=str(e)
            )
            db.session.add(log)
            db.session.commit()


def _check_single_project_logic(project_id):
    """
    检查单个项目的业务逻辑
    
    必须在一个应用上下文中被调用。
    
    参数：
        project_id (int)：项目ID
    """
    project = MonitoredProject.query.get(project_id)
    if not project or (not project.is_enabled and not project.is_retrying):
        logging.warning(f"⚠️ 项目 ID {project_id} 不存在或未启用且不在重试状态。")
        return

    # 检查项目是否被取消
    if project.is_cancelled:
        logging.info(f"❌ 项目 {project.name} 已被取消，跳过检查。")
        project.is_cancelled = False  # 重置取消标记
        db.session.commit()
        return

    logging.info(f"\n📦 检查项目: {project.name} ({project.repo_url})")
    
    latest_commit, status = get_latest_commit(project.repo_url)
    project.last_check_time = datetime.utcnow()
    log = None

    if not latest_commit:
        # 未能获取最新提交 - 记录日志
        project.last_check_status = status
        logging.warning(f"⚠️ 未能获取最新提交，状态: {status}")
        
        # 如果不是手动终止的重试，增加重试计数
        if project.is_retrying and status != "Cancelled":
            project.retry_count += 1
            project.last_check_failure_time = datetime.utcnow()
            logging.info(f"🔄 项目 {project.name} 检查失败，这是第 {project.retry_count} 次重试")
        elif not project.is_retrying:
            # 首次失败，启动重试机制
            project.is_retrying = True
            project.retry_count = 1
            project.last_check_failure_time = datetime.utcnow()
            logging.info(f"🔄 项目 {project.name} 首次检查失败，启动重试机制")
        
        # 记录错误日志
        log = Log(
            project_id=project_id, 
            timestamp=datetime.utcnow(),
            status="error", 
            details=f"未能获取最新提交，状态: {status}"
        )
    else:
        # 检查成功
        previous_commit = project.last_commit_sha
        
        if project.is_retrying:
            # 重试成功 - 记录日志
            logging.info(f"✅ 项目 {project.name} 重试成功，重置重试状态")
            project.is_retrying = False
            project.retry_count = 0
            project.last_check_failure_time = None
            
            log = Log(
                project_id=project_id, 
                timestamp=datetime.utcnow(),
                status="success", 
                details=f"重试成功，当前提交: {latest_commit[:7]}",
                commit_hash=latest_commit
            )
        elif not previous_commit:
            # 首次监控，记录初始提交 - 记录日志
            logging.info(f"🔔 首次监控，记录初始提交: {latest_commit}")
            log = Log(
                project_id=project_id, 
                timestamp=datetime.utcnow(),
                status="success", 
                details=f"首次监控，记录初始提交: {latest_commit}",
                commit_hash=latest_commit
            )
        elif previous_commit != latest_commit:
            # 发现新提交 - 记录日志
            logging.warning(f"🔄 发现新提交！旧: {previous_commit[:7]} → 新: {latest_commit[:7]}")
            log = Log(
                project_id=project_id, 
                timestamp=datetime.utcnow(),
                status="success", 
                details=f"发现新提交！旧: {previous_commit[:7]} → 新: {latest_commit[:7]}",
                commit_hash=latest_commit
            )
            # 如果启用了通知，提交后台任务发送通知
            if project.notify_on_update:
                executor.submit(handle_update_notification, project.id, previous_commit, latest_commit)
        else:
            # 无新提交 - 不记录日志，只更新项目状态
            logging.info(f"✅ 无新提交，当前: {latest_commit[:7]}")
        
        # 更新项目状态和最后提交SHA值
        project.last_check_status = "Updated" if previous_commit != latest_commit else "No new commits"
        project.last_commit_sha = latest_commit

    # 仅在有重要事件时保存日志
    if log:
        db.session.add(log)
        try:
            db.session.commit()
            logging.info(f"\n✅ 项目 {project.name} 数据库状态更新完成。")
        except Exception as e:
            logging.error(f"❌ 数据库提交失败: {str(e)}", exc_info=True)
            db.session.rollback()
    else:
        # 无新提交，只更新项目状态，不记录日志
        try:
            db.session.commit()
            logging.info(f"\n✅ 项目 {project.name} 数据库状态更新完成（无日志记录）。")
        except Exception as e:
            logging.error(f"❌ 数据库提交失败: {str(e)}", exc_info=True)
            db.session.rollback()


def _check_repo_updates_logic():
    """
    包含所有业务逻辑的核心函数
    
    检查所有启用的项目和正在重试的项目。
    必须在一个应用上下文中被调用。
    """
    # 获取所有启用的项目
    enabled_projects = MonitoredProject.query.filter_by(is_enabled=True).all()
    
    # 获取所有正在重试的项目
    retrying_projects = MonitoredProject.query.filter_by(is_retrying=True).all()
    
    # 合并两个列表，避免重复
    all_projects = list(enabled_projects)
    project_ids = {p.id for p in enabled_projects}
    for project in retrying_projects:
        if project.id not in project_ids:
            all_projects.append(project)
    
    if not all_projects:
        logging.warning("⚠️ 数据库中没有已启用的监控项目或需要重试的项目。")
        return

    logging.info(f"🔍 发现 {len(all_projects)} 个项目需要检查（{len(enabled_projects)} 个启用项目，{len(retrying_projects)} 个重试项目）。")

    # 检查每个项目
    for project in all_projects:
        _check_single_project_logic(project.id)


def check_single_project(project_id):
    """
    检查单个项目的包装函数
    
    调度器将调用此函数，它会创建应用上下文并调用核心逻辑。
    
    参数：
        project_id (int)：项目ID
    """
    logging.info(f"\n🚀 开始检查项目 ID: {project_id}")
    # 创建一个应用实例，但不启动新的调度器
    app = create_app(start_scheduler=False)
    with app.app_context():
        _check_single_project_logic(project_id)
    logging.info(f"\n📌 项目 ID {project_id} 检查完成")


def check_repo_updates():
    """
    检查所有仓库更新的包装函数
    
    调度器将调用此函数，它会创建应用上下文并调用核心逻辑。
    """
    logging.info("\n🚀 开始数据库驱动的仓库更新检查")
    # 创建一个应用实例，但不启动新的调度器
    app = create_app(start_scheduler=False)
    with app.app_context():
        _check_repo_updates_logic()
    logging.info("\n📌 所有项目检查完成")


if __name__ == "__main__":
    """
    脚本主入口
    
    直接调用检查所有仓库更新的函数，用于手动运行。
    """
    logging.info("🌟 Git仓库监控脚本启动 (数据库模式 - 手动运行)")
    # 直接调用包装函数，它会自己处理应用上下文
    check_repo_updates()
    logging.info("👋 脚本执行结束")
