
from datetime import timedelta

from api.extensions import db
from api.orm_models import PatternAlertORM
from api.repositories.pattern_repository import PatternRepository
from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS


class PatternService:

    def __init__(self, repository=None):
        self.repository = repository or PatternRepository()

    def detect_patterns(self):
        try:
            reports = self.repository.get_all_reports()
            alerts = self.repository.get_all_alerts()

            # Group reports by unit and event type.
            groups = {}

            for report in reports:
                key = (report.unit_id, report.event_type)
                groups.setdefault(key, []).append(report)

            # Process each group.
            for (unit_id, event_type), group_reports in groups.items():

                group_reports.sort(key=lambda report: report.submitted_at)

                # Check rolling time windows.
                for current_report in group_reports:
                    window_end = current_report.submitted_at.date()
                    window_start = (
                        window_end - timedelta(days=PATTERN_WINDOW_DAYS)
                    )

                    matching_reports = [
                        report
                        for report in group_reports
                        if window_start
                        <= report.submitted_at.date()
                        <= window_end
                    ]

                    if len(matching_reports) < PATTERN_COUNT:
                        continue

                    report_ids = {
                        report.report_id for report in matching_reports
                    }

                    existing_alert = self._find_overlapping_alert(
                        alerts,
                        unit_id,
                        event_type,
                        window_start,
                        window_end,
                    )

                    if existing_alert:
                        existing_ids = set(existing_alert.report_ids)

                        existing_alert.report_ids = (
                            existing_alert.report_ids
                            + [
                                report_id
                                for report_id in report_ids
                                if report_id not in existing_ids
                            ]
                        )

                        existing_alert.window_start = min(
                            existing_alert.window_start,
                            window_start,
                        )

                        existing_alert.window_end = max(
                            existing_alert.window_end,
                            window_end,
                        )

                    else:
                        new_alert = PatternAlertORM(
                            unit_id=unit_id,
                            event_type=event_type,
                            window_start=window_start,
                            window_end=window_end,
                            report_ids=list(report_ids),
                        )

                        alerts.append(new_alert)

        
            self.repository.save_alerts(alerts)
            db.session.commit()

            return alerts

        except Exception:
            db.session.rollback()
            raise


    @staticmethod
    def _find_overlapping_alert(
        alerts,
        unit_id,
        event_type,
        window_start,
        window_end,
    ):
        for alert in alerts:
            if (
                alert.unit_id == unit_id
                and alert.event_type == event_type
                and alert.window_start <= window_end
                and window_start <= alert.window_end
            ):
                return alert

        return None

    def get_all_alerts(self):
        alerts = self.repository.get_all_alerts()

        return [
            {
                "alert_id": alert.alert_id,
                "unit_id": alert.unit_id,
                "event_type": alert.event_type,
                "window_start": alert.window_start.isoformat(),
                "window_end": alert.window_end.isoformat(),
                "report_ids": alert.report_ids,
                "status": alert.status,
            }
            for alert in alerts
        ]