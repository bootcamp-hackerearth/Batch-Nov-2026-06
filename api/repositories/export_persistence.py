from datetime import date, datetime, time, timedelta

from api.extensions import db

from api.orm_models.event_report_orm import EventReportORM
from api.orm_models.case_orm import CaseORM

from api.mappers.case_mapper import case_from_row
from api.mappers.report_mapper import report_from_row


class ExportPersistence:

    def get_reports_with_cases(self, date_from: date, date_to: date):

        start_datetime = datetime.combine(date_from, time.min)
        end_datetime = datetime.combine(
            date_to + timedelta(days=1),
            time.min
        )

        results = (
            db.session.query(EventReportORM, CaseORM)
            .outerjoin(
                CaseORM,
                CaseORM.report_id == EventReportORM.report_id
            )
            .filter(
                EventReportORM.event_at >= start_datetime,
                EventReportORM.event_at < end_datetime
            )
            .all()
        )

        reports = []
        cases = []

        for report_row, case_row in results:
            reports.append(report_from_row(report_row))

            if case_row is not None:
                cases.append(case_from_row(case_row))

        return reports, cases