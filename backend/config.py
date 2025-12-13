import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-hard-to-guess-string'
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # --- 新增：上传文件配置 ---
    # 定义上传文件夹的绝对路径
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    
    # Flask-Migrate配置
    MIGRATIONS_FOLDER = os.path.join(basedir, 'migrations')
