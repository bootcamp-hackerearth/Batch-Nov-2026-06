
from datetime import datetime, timezone
from api.extensions import db
from api.orm_models import (
    EventReport,
    CaseRecord,
    ReporterIdentityRecord,
    NotificationRecord
)
class ReportRepository:
    @staticmethod
    def get_all_reports():
        return EventReport.query.order_by(
            EventReport.submitted_at.desc()
        ).all()
    @staticmethod
    def save_report_bundle(report_record, case_record, reporter_ref=None, notification_channels=None):
        try:
            db.session.add(report_record)
            db.session.flush()
            if reporter_ref is not None:
                identity_record = ReporterIdentityRecord(
                    report_id=report_record.report_id,
                    reporter_ref=reporter_ref
                )
                db.session.add(identity_record)
            db.session.add(case_record)
            db.session.flush()
            for channel in notification_channels or []:
                notification = NotificationRecord(
                    case_id=case_record.case_id,
                    recipient_role="safety_lead",
                    channel=channel,
                    status="sent",
                    sent_at=datetime.now(timezone.utc)
                )
                db.session.add(notification)
            db.session.commit()
            return report_record, case_record
        except Exception:
            db.session.rollback()
            raise
