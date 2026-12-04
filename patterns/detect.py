
from datetime import timedelta, date
from uuid import UUID

from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS
from models.pattern_alert import PatternAlert
from models.enums import EventType, AlertStatus


class PatternDetectionService:

    PATTERN_COUNT = PATTERN_COUNT
    PATTERN_WINDOW_DAYS = PATTERN_WINDOW_DAYS

    def __init__(self, repository):
        self.repository = repository

    # 1. Detect recurring patterns
    def detect_patterns(self):

        reports = self.repository.load_reports()
        alerts = self.repository.load_pattern_alerts()

        # Group reports by unit and event type
        groups = {}

        for report in reports:
            key = (report.unit_id, report.event_type)

            if key not in groups:
                groups[key] = []

            groups[key].append(report)

        # Process each group
        for (unit_id, event_type), group_reports in groups.items():

            # Sort reports chronologically
            group_reports.sort(key=lambda r: r.submitted_at)

            # Check rolling 30-day windows
            for current_report in group_reports:

                window_end = current_report.submitted_at.date()
                window_start = window_end - timedelta(days=self.PATTERN_WINDOW_DAYS)

                matching_reports = [
                    report for report in group_reports
                    if window_start <= report.submitted_at.date() <= window_end
                ]

                # At least 3 matching reports required
                if len(matching_reports) < self.PATTERN_COUNT:
                    continue

                report_ids = {
                    report.report_id for report in matching_reports
                }

                existing_alert = self._find_overlapping_alert(
                    alerts,
                    unit_id,
                    event_type,
                    window_start,
                    window_end
                )

                if existing_alert:

                    # Add only missing report IDs
                    existing_ids = set(existing_alert.report_ids)

                    existing_alert.report_ids.extend(
                        report_id for report_id in report_ids
                        if report_id not in existing_ids
                    )

                else:

                    # Create a new pattern alert
                    new_alert = PatternAlert(
                        unit_id=unit_id,
                        event_type=event_type,
                        window_start=window_start,
                        window_end=window_end,
                        report_ids=list(report_ids)
                    )

                    alerts.append(new_alert)

        self.repository.save_pattern_alerts(alerts)

        return alerts

    # 2. Find an overlapping alert
    def _find_overlapping_alert(
        self,
        alerts,
        unit_id,
        event_type,
        window_start,
        window_end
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

    # 3. Mark alert as reviewed
    def review_alert(self, alert_id: UUID):

        alerts = self.repository.load_pattern_alerts()

        for alert in alerts:
            if alert.alert_id == alert_id:
                alert.status = AlertStatus.REVIEWED
                self.repository.save_pattern_alerts(alerts)
                return alert

        raise ValueError("Pattern alert not found")

    # 4. Link alert to a pattern review
    def link_alert(self, alert_id: UUID):

        alerts = self.repository.load_pattern_alerts()

        for alert in alerts:
            if alert.alert_id == alert_id:
                alert.status = AlertStatus.LINKED
                self.repository.save_pattern_alerts(alerts)
                return alert

        raise ValueError("Pattern alert not found")



    # 5. Get a specific alert
    def get_alert(self, alert_id: UUID):

        alerts = self.repository.load_pattern_alerts()

        for alert in alerts:
            if alert.alert_id == alert_id:
                return alert

        raise ValueError("Pattern alert not found")

    # 6. Get all alerts
    def get_all_alerts(self):

        return self.repository.load_pattern_alerts()

    # 7. Display a specific alert
    def display_alert(self, alert_id: UUID):

        alert = self.get_alert(alert_id)

        print("\n" + "=" * 55)
        print("             PATTERN ALERT DETAILS")
        print("=" * 55)

        print(f"Alert ID       : {alert.alert_id}")
        print(f"Unit ID        : {alert.unit_id}")
        print(f"Event Type     : {alert.event_type.value}")
        print(f"Window Start   : {alert.window_start}")
        print(f"Window End     : {alert.window_end}")
        print(f"Status         : {alert.status.value}")

        print(f"\nRelated Reports ({len(alert.report_ids)}):")

        for report_id in alert.report_ids:
            print(f"  - {report_id}")

        print("=" * 55)

    # 8. Display all alerts
    def display_all_alerts(self):

        alerts = self.get_all_alerts()

        if not alerts:
            print("\nNo pattern alerts found.")
            return

        print("\n" + "=" * 100)
        print("                              PATTERN ALERTS")
        print("=" * 100)

        print(
            f"{'Alert ID':<38}"
            f"{'Unit':<10}"
            f"{'Event Type':<15}"
            f"{'Reports':<10}"
            f"{'Status':<12}"
        )

        print("-" * 100)

        for alert in alerts:

            print(
                f"{str(alert.alert_id):<38}"
                f"{alert.unit_id:<10}"
                f"{alert.event_type.value:<15}"
                f"{len(alert.report_ids):<10}"
                f"{alert.status.value:<12}"
            )

        print("=" * 100)
        print(f"Total Alerts: {len(alerts)}")
