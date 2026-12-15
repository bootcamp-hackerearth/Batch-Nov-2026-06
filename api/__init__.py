from flask import Flask
from api.blueprints.reports import reports_bp
from api.config import DevelopmentConfig
from api.extensions import db, migrate, cors


def create_app(config_class=DevelopmentConfig):
    # create the Flask application
    app = Flask(__name__)

    # loads the database and application settings
    app.config.from_object(config_class)

    db.init_app(app) # connect SQLAlchemy and Flask app
    migrate.init_app(app, db) # enable db migrations
    cors.init_app(app) # enable cross-origin requsts

    # Import ORM models so SQLAlchemy can register them
    from api import orm_models

    app.register_blueprint(reports_bp, url_prefix="/api/v1")

    return app
