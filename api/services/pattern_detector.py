
from datetime import timedelta

from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS
from models.pattern_alert import PatternAlert


class PatternDetector:

    def detect(self, report, all_reports, existing_alerts):

        # 1. Define the detection window
        window_end = report.submitted_at.date()
        window_start = (
            window_end - timedelta(days=PATTERN_WINDOW_DAYS)
        )

        # 2. Find matching reports
        matching_reports = [
            item for item in all_reports
            if (
                item.unit_id == report.unit_id
                and item.event_type == report.event_type
                and window_start <= item.submitted_at.date() <= window_end
            )
        ]


        # 4. Collect unique report IDs
        report_ids = list({
            item.report_id for item in matching_reports
        })

        # 3. Check whether the minimum count is reached
        if len(report_ids) < PATTERN_COUNT:
            return None

        # 5. Look for an existing overlapping alert
        for alert in existing_alerts:

            if (
                alert.unit_id == report.unit_id
                and alert.event_type == report.event_type
                and alert.window_start <= window_end
                and window_start <= alert.window_end
            ):
                # Extend the existing alert
                existing_ids = set(alert.report_ids)

                alert.report_ids = list(
                    existing_ids.union(report_ids)
                )

                alert.window_start = min(
                    alert.window_start, window_start
                )

                alert.window_end = max(
                    alert.window_end, window_end
                )

                return alert

        # 6. No existing alert: create a new one
        return PatternAlert(
            unit_id=report.unit_id,
            event_type=report.event_type,
            window_start=window_start,
            window_end=window_end,
            report_ids=report_ids
        )
