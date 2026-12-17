from api.orm_models import (
    EventReportORM,
    CaseORM,
    ReporterIdentityORM,
    NotificationORM,
)

from api.extensions import db
from datetime import timedelta

class ReportRepository:

    def save_submission(
        self,
        report_record,
        case_record,
        identity_record=None,
        notification_records=None,
    ):
        db.session.add(report_record)
        db.session.add(case_record)

        if identity_record:
            db.session.add(identity_record)

        if notification_records:
            db.session.add_all(notification_records)

    def get_reports_by_date_range(self, date_from, date_to):
        return EventReportORM.query.filter(
            EventReportORM.event_at >= date_from,
            EventReportORM.event_at < date_to + timedelta(days=1),
        ).all()