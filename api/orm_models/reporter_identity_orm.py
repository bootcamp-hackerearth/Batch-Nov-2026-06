
from api.extensions import db


class ReporterIdentityORM(db.Model):
    __tablename__ = "reporter_identity"

    report_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True
    )

    reporter_ref = db.Column(
        db.String(100),
        nullable=False
    )
