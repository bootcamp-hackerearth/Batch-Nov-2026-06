from sqlalchemy import CHAR
from api.extensions import db

class ReporterIdentity(db.Model):
    """Stores reporter follow-up identity separately from the event report."""

    __tablename__ = "reporter_identity"

    report_id = db.Column(
        CHAR(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True
    )

    reporter_ref = db.Column(
        db.String(255),
        nullable=False
    )

    event_report = db.relationship(
        "EventReport",
        back_populates="reporter_identity"
    )

    def __repr__(self):
        return f"<ReporterIdentity {self.report_id}>"

