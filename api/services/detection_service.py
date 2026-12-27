from datetime import timedelta
from sqlalchemy import select
from collections import defaultdict

from api.extensions import db
from api.orm_models import EventReport, PatternAlert
from models.enums import AlertStatus
from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS


class PatternDetectionService:

    PATTERN_COUNT = PATTERN_COUNT
    PATTERN_WINDOW_DAYS = PATTERN_WINDOW_DAYS

    def get_reports(self):
        query = select(EventReport)
        reports = db.session.execute(query).scalars().all()

        return reports

    def group_reports(self, reports):
        grouped_reports = defaultdict(list)

        for report in reports:
            key = (report.unit_id, report.event_type)
            grouped_reports[key].append(report)

        return grouped_reports

    def create_alert(self, unit_id, event_type, reports, window_start, window_end):
        alert = PatternAlert(
            unit_id=unit_id,
            event_type=event_type,
            window_start=window_start,
            window_end=window_end,
            report_ids=[report.report_id for report in reports],
            status=AlertStatus.NEW
        )

        db.session.add(alert)

        return alert

    def find_existing_alert(self, unit_id, event_type, window_start, window_end):
        query = select(PatternAlert).where(
            PatternAlert.unit_id == unit_id,
            PatternAlert.event_type == event_type,
            PatternAlert.window_start <= window_end,
            PatternAlert.window_end >= window_start
        )

        return db.session.execute(query).scalars().first()

    def update_alert(self, alert, reports, window_start, window_end):

        existing_ids = set(alert.report_ids)

        new_ids = [
            report.report_id
            for report in reports
            if report.report_id not in existing_ids
        ]

        alert.report_ids = alert.report_ids + new_ids

        alert.window_start = window_start
        alert.window_end = window_end

        return alert


    def detect_patterns(self):
        reports = self.get_reports()
        grouped_reports = self.group_reports(reports)

        detected_alerts = []

        for (unit_id, event_type), group_reports in grouped_reports.items():

            # Sort reports chronologically by date
            group_reports.sort(
                key=lambda report: report.submitted_at.date()
            )
            # Check a rolling window for each report
            for current_report in group_reports:

                window_end = current_report.submitted_at.date()
                window_start = window_end - timedelta(
                    days=self.PATTERN_WINDOW_DAYS - 1
                )

                matching_reports = [
                    report for report in group_reports
                    if window_start <= report.submitted_at.date() <= window_end
                ]

                if len(matching_reports) < self.PATTERN_COUNT:
                    continue

                alert = self.find_existing_alert(
                    unit_id, event_type, window_start, window_end
                )

                if alert:
                    self.update_alert(
                        alert,
                        matching_reports,
                        window_start,
                        window_end
                    )
                else:
                    alert = self.create_alert(
                        unit_id,
                        event_type,
                        matching_reports,
                        window_start,
                        window_end
                    )

                if alert not in detected_alerts:
                    detected_alerts.append(alert)

        return detected_alerts