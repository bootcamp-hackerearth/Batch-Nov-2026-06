from sqlalchemy import select

from api.extensions import db
from api.orm_models import EventReport, Case


class ExportRepository:

    def get_regulatory_reports(self, start_datetime, end_datetime):

        query = (
            select(EventReport, Case)
            .join(
                Case,
                EventReport.report_id == Case.report_id
            )
            .where(
                EventReport.event_at >= start_datetime,
                EventReport.event_at < end_datetime
            )
        )

        results = db.session.execute(query).all()

        return results