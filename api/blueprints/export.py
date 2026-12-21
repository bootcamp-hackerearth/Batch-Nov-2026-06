
import csv
import io

from datetime import date, datetime, time, timedelta

from flask import Blueprint, request, Response

from api.extensions import db
from api.orm_models import EventReportModel, CaseModel

from api.errors import InvalidDateRangeError

from models.event_report import EventReport
from models.case import Case
from models.enums import (
    EventType,
    SeverityEstimate,
    CaseSeverity,
    CaseStatus,
    Priority
)

# Change this import to the actual module containing RegulatoryExporter
from reports.export import RegulatoryExporter


export_bp = Blueprint(
    "export",
    __name__,
    url_prefix="/api/v1/export"
)


@export_bp.route("/regulatory", methods=["GET"])
def export_regulatory():

    # 1. Get date parameters
    date_from = request.args.get("from")
    date_to = request.args.get("to")

    if not date_from or not date_to:
        raise InvalidDateRangeError(
            "Both 'from' and 'to' date parameters are required."
        )

    # 2. Parse dates
    try:
        date_from = date.fromisoformat(date_from)
        date_to = date.fromisoformat(date_to)

    except ValueError:
        raise InvalidDateRangeError(
            "Dates must use YYYY-MM-DD format."
        )

    # 3. Validate date range
    if date_from > date_to:
        raise InvalidDateRangeError(
            "date_from cannot be after date_to."
        )

    # 4. Retrieve reports within the event date range
    start_datetime = datetime.combine(date_from, time.min)

    end_datetime = datetime.combine(
        date_to + timedelta(days=1),
        time.min
    )

    report_models = db.session.execute(
        db.select(EventReportModel).where(
            EventReportModel.event_at >= start_datetime,
            EventReportModel.event_at < end_datetime
        )
    ).scalars().all()

    # 5. Retrieve associated cases
    case_models = db.session.execute(
        db.select(CaseModel)
    ).scalars().all()

    # 6. Convert ORM reports to Sprint 1 dataclasses
    reports = [
        EventReport(
            event_at=r.event_at,
            unit_id=r.unit_id,
            event_type=EventType(r.event_type),
            severity_estimate=SeverityEstimate(r.severity_estimate),
            narrative=r.narrative,
            report_id=r.report_id,
            submitted_at=r.submitted_at,
            high_alert_medicine_tag=r.high_alert_medicine_tag
        )
        for r in report_models
    ]

    # 7. Convert ORM cases to Sprint 1 dataclasses
    cases = [
        Case(
            report_id=c.report_id,
            severity=CaseSeverity(c.severity),
            priority=Priority(c.priority),
            case_id=c.case_id,
            status=CaseStatus(c.status),
            root_cause=c.root_cause,
            opened_at=c.opened_at,
            closed_at=c.closed_at,
            closing_note=c.closing_note
        )
        for c in case_models
    ]

    # 8. Use existing Sprint 1 exporter
    exporter = RegulatoryExporter()

    csv_text = exporter.export_csv(
        reports,
        cases,
        date_from=date_from,
        date_to=date_to
    )

    # 9. Return downloadable CSV
    filename = (
        f"regulatory_export_{date_from}_{date_to}.csv"
    )

    return Response(
        csv_text,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                f'attachment; filename="{filename}"'
        }
    )
