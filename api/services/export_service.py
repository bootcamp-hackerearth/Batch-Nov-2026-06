import csv
import io

from api.repositories.export_repository import ExportRepository


class ExportService:

    def __init__(self):
        self.export_repository = ExportRepository()

    def generate_regulatory_export(self, start_datetime, end_datetime):

        # 1. Retrieve reports and their associated cases
        results = self.export_repository.get_regulatory_reports(
            start_datetime,
            end_datetime
        )

        # 2. Create an in-memory CSV file
        output = io.StringIO()
        writer = csv.writer(output)

        # 3. Write CSV column headings
        writer.writerow([
            "event_at",
            "unit_id",
            "event_type",
            "severity_estimate",
            "case_status"
        ])

        # 4. Write report and case data
        for report, case in results:
            writer.writerow([
                report.event_at.isoformat(),
                report.unit_id,
                report.event_type.value,
                report.severity_estimate.value,
                case.status.value
            ])

        # 5. Get CSV content
        csv_content = output.getvalue()
        output.close()

        return csv_content