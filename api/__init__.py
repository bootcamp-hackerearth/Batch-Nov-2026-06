
from flask import Flask

from api.config import DevelopmentConfig
from api.extensions import db, migrate, cors
from api.errors import register_error_handlers


def create_app(config_class=DevelopmentConfig):

    app = Flask(__name__)
    

    # Load configuration
    app.config.from_object(config_class)

    from intake.validation import ReportValidator
    from utilities.utilities import load_name_list

    app.extensions["report_validator"] = ReportValidator(
        load_name_list("data/name_list.json")
)


    register_error_handlers(app)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)

    # Import ORM models so SQLAlchemy registers them
    from api import orm_models

    # Register API blueprints
    from api.blueprints.reports import reports_bp
    from api.blueprints.cases import cases_bp
    from api.blueprints.actions import actions_bp
    from api.blueprints.patterns import patterns_bp
    from api.blueprints.export import export_bp

    app.register_blueprint(reports_bp)
    app.register_blueprint(cases_bp)
    app.register_blueprint(actions_bp)
    app.register_blueprint(patterns_bp)
    app.register_blueprint(export_bp)

    @app.route("/health", methods=["GET"])
    def health():
        return {
            "status": "success",
            "message": "Adverse Event Reporting API is running"
        }, 200

    return app
