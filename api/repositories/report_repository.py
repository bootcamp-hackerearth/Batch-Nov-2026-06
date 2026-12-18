
from api.extensions import db

from api.time_utils import to_db

from api.orm_models.event_report_orm import EventReportORM
from api.orm_models.case_orm import CaseORM
from api.orm_models.notification_orm import NotificationORM
from api.orm_models.reporter_identity_orm import ReporterIdentityORM
from api.orm_models.pattern_alert_orm import PatternAlertORM


class ReportPersistence:

    def save_report_bundle(
        self,
        report,
        case,
        notifications,
        identity = None,
        alert = None
    ):

        try:
            # 1. Convert EventReport dataclass to ORM object
            report_row = EventReportORM(
                report_id=str(report.report_id),
                event_at=to_db(report.event_at),
                unit_id=report.unit_id,
                event_type=report.event_type.value,
                severity_estimate=report.severity_estimate.value,
                narrative=report.narrative,
                submitted_at=to_db(report.submitted_at),
                high_alert_medicine_tag=report.high_alert_medicine_tag
            )

            # 2. Add report to database session
            db.session.add(report_row)

            # 3. Insert report before its dependent case
            db.session.flush()

            # 4. Convert Case dataclass to ORM object
            case_row = CaseORM(
                case_id=str(case.case_id),
                report_id=str(case.report_id),
                severity=case.severity.value,
                priority=case.priority.value,
                status=case.status.value,
                root_cause=case.root_cause,
                opened_at=to_db(case.opened_at),
                closed_at=to_db(case.closed_at),
                closing_note=case.closing_note
            )

            db.session.add(case_row)

            db.session.flush()

            # 5. Convert Notification dataclasses to ORM objects
            notification_rows = []

            for notification in notifications:
                notification_row = NotificationORM(
                    id=str(notification.id),
                    case_id=str(notification.case_id),
                    recipient_role=notification.recipient_role,
                    channel=notification.channel.value,
                    sent_at=to_db(notification.sent_at),
                    status=notification.status
                )

                notification_rows.append(notification_row)

            db.session.add_all(notification_rows)

            # 6. Save reporter identity only when provided
            if identity is not None:
                identity_row = ReporterIdentityORM(
                    report_id=str(identity.report_id),
                    reporter_ref=identity.reporter_ref
                )

                db.session.add(identity_row)


            # 7. Save pattern alert when provided
            if alert is not None:

                alert_row = db.session.get(
                    PatternAlertORM,
                    str(alert.alert_id)
                )

                if alert_row is None:
                    # New alert: insert
                    alert_row = PatternAlertORM(
                        alert_id=str(alert.alert_id),
                        unit_id=alert.unit_id,
                        event_type=alert.event_type.value,
                        window_start=alert.window_start,
                        window_end=alert.window_end,
                        report_ids=[
                            str(report_id)
                            for report_id in alert.report_ids
                        ],
                        status=alert.status.value
                    )

                    db.session.add(alert_row)

                else:
                    # Existing alert: update
                    alert_row.report_ids = [
                        str(report_id)
                        for report_id in alert.report_ids
                    ]

                    alert_row.window_start = alert.window_start
                    alert_row.window_end = alert.window_end

                # raise RuntimeError("Testing database rollback")

            # 8. Commit all rows together
            db.session.commit()

        except Exception:
            # If anything fails, undo all database changes
            db.session.rollback()
            raise


    def get_recent_reports(self, unit_id, event_type, since):
        return (
            db.session.query(EventReportORM)
            .filter(
                EventReportORM.unit_id == unit_id,
                EventReportORM.event_type == event_type.value,
                EventReportORM.submitted_at >= since,
            )
            .all()
        )
