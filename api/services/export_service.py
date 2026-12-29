import csv
import io
from datetime import date, datetime

from api.repositories.report_repository import ReportRepository
from api.repositories.case_repository import CaseRepository
from exceptions import InvalidDateRangeError
from api.errors import (
    APIValidationError,
    DataIntegrityError,
)


class ExportService:

    COLUMNS = (
        "event_date",
        "unit",
        "type",
        "severity",
        "case_status",
    )

    def __init__(self, report_repository=None, case_repository=None):
        self.report_repository = report_repository or ReportRepository()
        self.case_repository = case_repository or CaseRepository()

    def export_csv(self, date_from: date, date_to: date):

        if (
            not isinstance(date_from, date)
            or isinstance(date_from, datetime)
            or not isinstance(date_to, date)
            or isinstance(date_to, datetime)
        ):
            raise APIValidationError(
                "Both dates must be valid dates."
            )

        if date_from > date_to:
            raise InvalidDateRangeError(
                "date_from cannot be after date_to"
            )

        reports = self.report_repository.get_reports_by_date_range(
            date_from,
            date_to,
        )

        report_ids = [report.report_id for report in reports]

        cases = self.case_repository.get_cases_by_report_ids(report_ids)

        cases_by_report_id = {
            case.report_id: case
            for case in cases
        }

        rows = []

        for report in reports:
            case = cases_by_report_id.get(report.report_id)

            if case is None:
                raise DataIntegrityError(
                    f"No investigation case found for report {report.report_id}"
                )

            rows.append({
                "event_date": report.event_at.date().isoformat(),
                "unit": report.unit_id,
                "type": report.event_type,
                "severity": case.severity,
                "case_status": case.status,
            })

        rows.sort(key=lambda row: row["event_date"])

        # creates a file-like object in memory
        buffer = io.StringIO()

        # converts dictionaries into CSV rows
        writer = csv.DictWriter(
            buffer,
            fieldnames=self.COLUMNS,
            lineterminator="\n",
        )

        # write the column names as first csv row
        writer.writeheader()

        # write actual data
        writer.writerows(rows)

        # retrieves the complete csv content as a Python string
        return buffer.getvalue()
