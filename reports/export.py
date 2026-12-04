import csv
from datetime import date
import io
from pathlib import Path
from models.event_report import EventReport
from models.case import Case
from models.enums import CaseSeverity
from exceptions import InvalidDateRangeError , DuplicateCaseError

class RegulatoryExporter:
    COLUMNS = (
        "event_date",
        "unit",
        "type",
        "severity",
        "case_status",
    )

    def _in_range(self, report: EventReport, date_from: date, date_to: date) -> bool:
        report_date = report.event_at.date()
        return date_from <= report_date <= date_to


    

    def build_rows(self, reports: list[EventReport], cases: list[Case],*,date_from: date,date_to: date,) -> list[dict]:
        
        if date_from > date_to:
            raise InvalidDateRangeError("date_from cannot be after date_to")

        cases_by_report_id = {}

        for case in cases:
            if case.report_id in cases_by_report_id:
                raise DuplicateCaseError(f"Multiple cases found for report {case.report_id}")
            cases_by_report_id[case.report_id] = case

        rows = []

        for report in reports:
            if not self._in_range(report, date_from, date_to):
                continue

            case = cases_by_report_id.get(report.report_id)

            rows.append({
                "event_date": report.event_at.date().isoformat(),
                "unit": report.unit_id,
                "type": report.event_type.value,
                "severity": case.severity.value if case else "unknown",
                "case_status": case.status.value if case else "unknown",
            })

        rows.sort(key=lambda row: row["event_date"])

        return rows

    def export_csv(self, reports: list[EventReport], cases: list[Case], *, date_from: date, date_to: date,) -> str:
        rows = self.build_rows(
            reports,
            cases,
            date_from=date_from,
            date_to=date_to,
        )

        buffer = io.StringIO()
        writer = csv.DictWriter(
            buffer,
            fieldnames=self.COLUMNS,
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)

        return buffer.getvalue()


    def save_csv(self, path: Path, reports: list[EventReport], cases: list[Case],
        *,
        date_from: date,
        date_to: date,) -> Path:
        csv_text = self.export_csv(
            reports,
            cases,
            date_from=date_from,
            date_to=date_to,
        )

        with open(path, "w", newline="", encoding="utf-8") as f:
            f.write(csv_text)

        return path