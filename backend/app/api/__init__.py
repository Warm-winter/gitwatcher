from flask import Blueprint

bp = Blueprint('api', __name__)

from app.api import auth, user, projects, ai_providers, settings, logs

# Register child blueprints
bp.register_blueprint(auth.bp)
bp.register_blueprint(user.bp)
bp.register_blueprint(projects.bp)
bp.register_blueprint(ai_providers.bp)
bp.register_blueprint(settings.bp)
bp.register_blueprint(logs.bp)
