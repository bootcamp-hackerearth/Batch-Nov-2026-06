from flask import Flask

from api.config import DevelopmentConfig
from api.extensions import db, migrate, cors
from api.errors import register_error_handlers
from api import orm_models
from api.blueprints.reports import reports_bp
from api.blueprints.cases import cases_bp
from api.blueprints.actions import actions_bp
from api.blueprints.patterns import patterns_bp
from api.blueprints.export import export_bp
from api.blueprints.dashboard import dashboard_bp
from dotenv import load_dotenv


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)

    load_dotenv()

    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)
    app.register_blueprint(reports_bp)
    app.register_blueprint(cases_bp)
    app.register_blueprint(actions_bp)
    app.register_blueprint(patterns_bp)
    app.register_blueprint(export_bp)
    app.register_blueprint(dashboard_bp)

    register_error_handlers(app)

    return app