
from datetime import date

from api.repositories.export_persistence import ExportPersistence

from reports.export import RegulatoryExporter

from exceptions import InvalidDateRangeError


class ExportApiService:

    def __init__(self):
        self.persistence = ExportPersistence()
        self.exporter = RegulatoryExporter()

    def export(self, from_str, to_str):

        # 1. Check whether both dates are provided
        if not from_str or not to_str:
            raise InvalidDateRangeError("from and to are required")

        # 2. Convert date strings into Python date objects
        try:
            date_from = date.fromisoformat(from_str)
            date_to = date.fromisoformat(to_str)

        except ValueError:
            raise InvalidDateRangeError(
                "Dates must use YYYY-MM-DD format"
            )

        # 3. Strictly validate the date format
        if date_from.isoformat() != from_str or date_to.isoformat() != to_str:
            raise InvalidDateRangeError(
                "Dates must use YYYY-MM-DD format"
            )

        # 4. Fetch reports and cases from the database
        reports, cases = self.persistence.get_reports_with_cases(
            date_from,
            date_to
        )

        # 5. Generate CSV using the existing exporter
        csv_text = self.exporter.export_csv(
            reports,
            cases,
            date_from=date_from,
            date_to=date_to
        )

        # 6. Return CSV text and dates
        return csv_text, date_from, date_to
