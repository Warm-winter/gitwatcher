import os
import sys
from sqlalchemy import create_engine, update
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

# 将项目根目录添加到Python路径中
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.models.models import User

# --- 直接配置数据库 ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'app.db')

def reset_admin_password_direct():
    """
    直接连接数据库，重置 admin 用户的密码。
    """
    engine = create_engine(DATABASE_URI)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # 查询 admin 用户
        user = session.query(User).filter_by(username='admin').first()
        
        if user:
            print("找到了 admin 用户，正在重置密码...")
            # 直接生成新的密码哈希
            new_password_hash = generate_password_hash('admin')
            
            # 使用 SQLAlchemy Core 的 update 语句
            stmt = (
                update(User)
                .where(User.username == 'admin')
                .values(password_hash=new_password_hash)
            )
            session.execute(stmt)
            session.commit()
            print("密码已成功重置为 'admin'。")
        else:
            print("错误：未在数据库中找到 admin 用户。")
    except Exception as e:
        print(f"发生错误: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == '__main__':
    reset_admin_password_direct()
