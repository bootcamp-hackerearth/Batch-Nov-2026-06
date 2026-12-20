
from flask import Flask, jsonify

from api.extensions import db, migrate, cors
from api.errors import register_error_handlers
from api.config import DevelopmentConfig
from api.blueprints.reports import reports_bp
from api.blueprints.actions import actions_bp
from api.blueprints.cases import cases_bp
from api.blueprints.patterns import patterns_bp
from api.blueprints.export import export_bp


def create_app(config_class=DevelopmentConfig):

    # 1. Create Flask application
    app = Flask(__name__)

    app.config.from_object(config_class)

    # 3. Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)

    #registering blueprints
    app.register_blueprint(reports_bp)
    app.register_blueprint(cases_bp)
    app.register_blueprint(actions_bp)
    app.register_blueprint(patterns_bp)
    app.register_blueprint(export_bp)

    # 4. Import ORM models
    from api.orm_models import (
        EventReportORM,
        CaseORM,
        ActionORM,
        PatternAlertORM,
        NotificationORM,
        ReporterIdentityORM,
    )

    # 5. Register error handlers
    register_error_handlers(app)

    # 6. Health check endpoint
    @app.route("/api/v1/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok"}), 200

    #loading patients names
    with open("data/patient_name_list.txt", "r") as file:
        patient_names = {
            name.strip()
            for name in file
            if name.strip()
        }

    app.config["PATIENT_NAMES"] = patient_names


    return app
