from datetime import timedelta

from api.orm_models import EventReport, CaseRecord


class ExportRepository:

    def get_reports_by_date_range(self, date_from, date_to):

        return EventReport.query.filter(
            EventReport.event_at >= date_from,
            EventReport.event_at < date_to + timedelta(days=1)
        ).all()

    def get_all_cases(self):

        return CaseRecord.query.all()