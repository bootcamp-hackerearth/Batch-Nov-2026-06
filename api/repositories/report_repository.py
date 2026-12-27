from api.extensions import db

from api.orm_models import (
    EventReport,
    ReporterIdentity,
    Case,
    Notification as NotificationRecord
)


class ReportRepository:

    def create_report(self, report_data):
        report = EventReport(
            event_at=report_data["event_at"],
            unit_id=report_data["unit_id"],
            event_type=report_data["event_type"],
            severity_estimate=report_data["severity_estimate"],
            narrative=report_data["narrative"],
            high_alert_medicine_tag=report_data[
                "high_alert_medicine_tag"
            ]
        )

        db.session.add(report)
        db.session.flush()

        return report

    def create_reporter_identity(self, report_id, reporter_ref):
        reporter_identity = ReporterIdentity(
            report_id=report_id,
            reporter_ref=reporter_ref
        )

        db.session.add(reporter_identity)

        return reporter_identity

    def create_case(self, report_id, severity, priority):
        case = Case(
            report_id=report_id,
            severity=severity,
            priority=priority
        )

        db.session.add(case)
        db.session.flush()

        return case

    def create_notification(self, case_id, recipient_role, channel):
        notification = NotificationRecord(
            case_id=case_id,
            recipient_role=recipient_role,
            channel=channel,
            status="pending"
        )

        db.session.add(notification)

        return notification
