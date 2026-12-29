
from datetime import timedelta

from api.orm_models import PatternAlertRecord
from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS
from repositories.pattern_repository import PatternRepository


class PatternDetectionService:

    def __init__(self):
        self.repository = PatternRepository()

    def detect_patterns(self):

        reports = self.repository.get_all_reports()
        alerts = self.repository.get_all_alerts()

        groups = {}

        for report in reports:
            key = (report.unit_id, report.event_type)
            groups.setdefault(key, []).append(report)

        for (unit_id, event_type), group_reports in groups.items():

            for current_report in group_reports:

                window_end = current_report.submitted_at.date()
                window_start = window_end - timedelta(
                    days=PATTERN_WINDOW_DAYS
                )

                matching_reports = [
                    report for report in group_reports
                    if window_start <= report.submitted_at.date() <= window_end
                ]

                if len(matching_reports) < PATTERN_COUNT:
                    continue

                report_ids = {
                    report.report_id for report in matching_reports
                }

                existing_alert = next(
                    (
                        alert for alert in alerts
                        if alert.unit_id == unit_id
                        and alert.event_type == event_type
                        and alert.window_start <= window_end
                        and window_start <= alert.window_end
                    ),
                    None
                )

                if existing_alert:
                    existing_ids = set(existing_alert.report_ids)

                    existing_alert.report_ids = list(
                        existing_ids | report_ids
                    )

                    existing_alert.window_start = min(
                        existing_alert.window_start, window_start
                    )

                    existing_alert.window_end = max(
                        existing_alert.window_end, window_end
                    )

                else:
                    new_alert = PatternAlertRecord(
                        unit_id=unit_id,
                        event_type=event_type,
                        window_start=window_start,
                        window_end=window_end,
                        report_ids=list(report_ids)
                    )

                    self.repository.add_alert(new_alert)
                    alerts.append(new_alert)

        self.repository.save_changes()

        return alerts

    def get_patterns(self):
        return self.repository.get_all_alerts()
