from flask import Flask
from api.config import Config
from api.extensions import db, migrate
from api.errors import register_error_handlers


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    from api import orm_models
    from api.blueprints.reports import report_bp
    from api.blueprints.cases import case_bp
    from api.blueprints.actions import action_bp
    from api.blueprints.patterns import pattern_bp
    from api.blueprints.export import export_bp

    app.register_blueprint(report_bp)
    app.register_blueprint(case_bp)
    app.register_blueprint(action_bp)
    app.register_blueprint(pattern_bp)
    app.register_blueprint(export_bp)
    
    register_error_handlers(app)

    return app