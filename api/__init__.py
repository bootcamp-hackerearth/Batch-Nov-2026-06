from flask import Flask
from api.config import DevelopmentConfig
from api.extensions import db, migrate, cors
from api.blueprints.reports import reports_bp
from api.blueprints.cases import cases_bp
from api.blueprints.actions import actions_bp
from api.blueprints.patterns import patterns_bp
from api.blueprints.export import export_bp
from api.errors import register_error_handlers


def create_app(config_class=DevelopmentConfig):
    # create the Flask application
    app = Flask(__name__)

    # loads the database and application settings
    app.config.from_object(config_class)

    db.init_app(app) # connect SQLAlchemy and Flask app
    migrate.init_app(app, db) # enable db migrations
    cors.init_app(app) # enable cross-origin requsts
    register_error_handlers(app)

    # Import ORM models so SQLAlchemy can register them
    from api import orm_models

    api_prefix = app.config["API_PREFIX"]

    app.register_blueprint(reports_bp, url_prefix=api_prefix)
    app.register_blueprint(cases_bp, url_prefix=api_prefix)
    app.register_blueprint(actions_bp, url_prefix=api_prefix)
    app.register_blueprint(patterns_bp, url_prefix=api_prefix)
    app.register_blueprint(export_bp, url_prefix=api_prefix)

    return app
