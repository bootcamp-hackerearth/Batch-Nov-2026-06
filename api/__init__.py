
from flask import Flask, jsonify

from api.extensions import db, migrate, cors
from api.errors import register_error_handlers
from api.config import DevelopmentConfig


def create_app(config_name=None):

    # 1. Create Flask application
    app = Flask(__name__)

    app.config.from_object(DevelopmentConfig)

    # 3. Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app)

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

    return app
