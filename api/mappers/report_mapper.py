
from uuid import UUID

from models.event_report import EventReport
from models.pattern_alert import PatternAlert
from models.enums import EventType, SeverityEstimate, AlertStatus

from api.time_utils import from_db


def report_from_row(row):
    return EventReport(
        report_id=UUID(row.report_id),
        event_at=from_db(row.event_at),
        unit_id=row.unit_id,
        event_type=EventType(row.event_type),
        severity_estimate=SeverityEstimate(row.severity_estimate),
        narrative=row.narrative,
        submitted_at=from_db(row.submitted_at),
        high_alert_medicine_tag=row.high_alert_medicine_tag,
    )


def alert_from_row(row):
    return PatternAlert(
        alert_id=UUID(row.alert_id),
        unit_id=row.unit_id,
        event_type=EventType(row.event_type),
        window_start=row.window_start,
        window_end=row.window_end,
        report_ids=[UUID(report_id) for report_id in row.report_ids],
        status=AlertStatus(row.status),
    )
