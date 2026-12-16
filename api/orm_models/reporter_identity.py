from api.extensions import db


class ReporterIdentityORM(db.Model):
    __tablename__ = "reporter_identity"

    report_id = db.Column(
        db.String(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True,
    )

    reporter_ref = db.Column(
        db.Text,
        nullable=False,
    )

    report = db.relationship(
        "EventReportORM",
        back_populates="reporter_identity",
    )
