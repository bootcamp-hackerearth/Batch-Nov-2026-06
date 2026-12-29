from sqlalchemy import func
from api.orm_models import EventReport, CaseRecord, ActionRecord, PatternAlertRecord
from api.extensions import db

class DashboardRepository:

    def get_total_reports(self):
        return EventReport.query.count()

    def get_reports_by_unit(self):
        results = db.session.query(
            EventReport.unit_id,
            func.count(EventReport.report_id)
        ).group_by(EventReport.unit_id).all()

        return {unit: count for unit, count in results}

    def get_reports_by_type(self):
        results = db.session.query(
            EventReport.event_type,
            func.count(EventReport.report_id)
        ).group_by(EventReport.event_type).all()

        return {event_type: count for event_type, count in results}

    def get_reports_by_severity(self):
        results = db.session.query(
            EventReport.severity_estimate,
            func.count(EventReport.report_id)
        ).group_by(EventReport.severity_estimate).all()

        return {severity: count for severity, count in results}

    def get_total_cases(self):
        return CaseRecord.query.count()

    def get_cases_by_status(self):
        results = db.session.query(
            CaseRecord.status,
            func.count(CaseRecord.case_id)
        ).group_by(CaseRecord.status).all()

        return {status: count for status, count in results}

    def get_total_actions(self):
        return ActionRecord.query.count()

    def get_actions_by_status(self):
        results = db.session.query(
            ActionRecord.status,
            func.count(ActionRecord.action_id)
        ).group_by(ActionRecord.status).all()

        return {status: count for status, count in results}

    def get_total_pattern_alerts(self):
        return PatternAlertRecord.query.count()