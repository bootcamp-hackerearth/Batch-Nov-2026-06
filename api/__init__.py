
import os

from dotenv import load_dotenv
from flask import Flask

from api.extensions import db


def create_app():
    load_dotenv()

    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from api.orm_models import (
    EventReportORM,
    CaseORM,
    ActionORM,
    PatternAlertORM,
    NotificationORM,
    ReporterIdentityORM,
)

    return app
