
from datetime import datetime, timedelta, time

from config import PATTERN_COUNT, PATTERN_WINDOW_DAYS

from api.extensions import db
from api.orm_models import EventReportModel, PatternAlertModel


def detect_patterns_for_report(report):
    """
    Detect recurring patterns using the newly submitted report.

    Uses MySQL through SQLAlchemy instead of the
    Sprint 1 JSON repository.
    """

    # 1. Determine the rolling window
    window_end = report.submitted_at.date()

    window_start = (
        window_end - timedelta(days=PATTERN_WINDOW_DAYS)
    )

    start_datetime = datetime.combine(window_start, time.min)

    end_datetime = datetime.combine(
        window_end + timedelta(days=1),
        time.min
    )

    # 2. Retrieve matching reports from the same unit
    #    and with the same event type, within the window.
    matching_reports = db.session.execute(
        db.select(EventReportModel).where(
            EventReportModel.unit_id == report.unit_id,
            EventReportModel.event_type == report.event_type,
            EventReportModel.submitted_at >= start_datetime,
            EventReportModel.submitted_at < end_datetime
        )
    ).scalars().all()

    # 3. Check whether the minimum report count is reached
    if len(matching_reports) < PATTERN_COUNT:
        return None

    # Convert UUIDs to strings for MySQL JSON storage
    report_ids = sorted({
        str(item.report_id)
        for item in matching_reports
    })

    # 4. Find an existing overlapping alert
    existing_alert = db.session.execute(
        db.select(PatternAlertModel)
        .where(
            PatternAlertModel.unit_id == report.unit_id,
            PatternAlertModel.event_type == report.event_type,
            PatternAlertModel.window_start <= window_end,
            PatternAlertModel.window_end >= window_start
        )
        .order_by(PatternAlertModel.window_start)
        .limit(1)
    ).scalar_one_or_none()

    # 5. Update an existing overlapping alert
    if existing_alert:

        existing_ids = list(existing_alert.report_ids or [])

        for report_id in report_ids:
            if report_id not in existing_ids:
                existing_ids.append(report_id)

        # Reassign JSON list so SQLAlchemy detects the change
        existing_alert.report_ids = existing_ids

        return existing_alert

    # 6. Otherwise, create a new alert
    new_alert = PatternAlertModel(
        unit_id=report.unit_id,
        event_type=report.event_type,
        window_start=window_start,
        window_end=window_end,
        report_ids=report_ids,
        status="new"
    )

    db.session.add(new_alert)

    return new_alert
