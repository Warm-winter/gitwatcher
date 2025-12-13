import os
import sys

# 将当前目录添加到Python路径中
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from werkzeug.security import generate_password_hash
from app import create_app, db
from app.models.models import User

def create_admin_user():
    """
    使用Flask应用上下文创建admin用户。
    """
    # 创建应用实例，不启动定时任务
    app = create_app(start_scheduler=False)
    
    with app.app_context():
        try:
            # 检查用户是否已存在
            existing_user = User.query.filter_by(username='admin').first()
            if existing_user:
                print("用户 'admin' 已存在。")
                return

            print("正在创建新用户 'admin'...")
            # 创建新用户
            new_user = User(username='admin')
            new_user.password_hash = generate_password_hash('admin')
            # 添加到数据库
            db.session.add(new_user)
            db.session.commit()
            print("用户 'admin' 已成功创建。")
        except Exception as e:
            print(f"发生错误: {e}")
            db.session.rollback()

if __name__ == '__main__':
    create_admin_user()
