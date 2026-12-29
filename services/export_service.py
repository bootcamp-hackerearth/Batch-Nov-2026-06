import csv
import io
from datetime import date

from repositories.export_repository import ExportRepository


class ExportService:

    def __init__(self):
        self.repository = ExportRepository()

    def generate_regulatory_report(self, from_value, to_value):

        try:
            date_from = date.fromisoformat(from_value)
            date_to = date.fromisoformat(to_value)

        except (ValueError, TypeError):
            return {
                "error": "validation_error",
                "message": "Both dates are required in YYYY-MM-DD format."
            }, 422

        if date_from > date_to:
            return {
                "error": "validation_error",
                "message": "From date cannot be after to date."
            }, 422

        reports = self.repository.get_reports_by_date_range(
            date_from,
            date_to
        )

        cases = self.repository.get_all_cases()

        cases_by_report_id = {}

        for case in cases:

            if case.report_id in cases_by_report_id:
                return {
                    "error": "duplicate_case",
                    "message": f"Multiple cases found for report {case.report_id}."
                }, 422

            cases_by_report_id[case.report_id] = case

        rows = []

        for report in reports:

            case = cases_by_report_id.get(report.report_id)

            rows.append({
                "event_date": report.event_at.date().isoformat(),
                "unit": report.unit_id,
                "type": report.event_type,
                "severity": case.severity if case else "unknown",
                "case_status": case.status if case else "unknown"
            })

        rows.sort(key=lambda row: row["event_date"])

        output = io.StringIO()

        writer = csv.DictWriter(
            output,
            fieldnames=[
                "event_date",
                "unit",
                "type",
                "severity",
                "case_status"
            ],
            lineterminator="\n"
        )

        writer.writeheader()
        writer.writerows(rows)

        return output.getvalue(), 200