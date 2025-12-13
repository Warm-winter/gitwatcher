# backend/run.py

from app import create_app, db
from app.models.models import User, MonitoredProject, AIProvider, Log

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """为 `flask shell` 命令提供上下文"""
    return {'db': db, 'User': User, 'MonitoredProject': MonitoredProject, 
            'AIProvider': AIProvider, 'Log': Log}

if __name__ == '__main__':
    # 注意：生产环境应使用 Gunicorn 或 uWSGI
    app.run(host='0.0.0.0', port=9528, debug=True)
