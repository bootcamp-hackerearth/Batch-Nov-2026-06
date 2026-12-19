from flask import Blueprint, request, Response, jsonify
from sqlalchemy import select
from datetime import date, datetime, timedelta
import csv
import io

from api.extensions import db
from api.orm_models import EventReport, Case

export_bp = Blueprint(
    "regulatory_export",
    __name__,
    url_prefix="/api/v1/export"
)

@export_bp.route("/regulatory", methods=["GET"])
def regulatory_export():

    from_date = request.args.get("from")
    to_date = request.args.get("to")

    if not from_date or not to_date:
        return jsonify({
            "error": "missing_date_range",
            "message": "Both from and to dates are required."
        }), 422

    try:
        start_date = date.fromisoformat(from_date)
        end_date = date.fromisoformat(to_date)

    except ValueError:
        return jsonify({
            "error": "invalid_date_format",
            "message": "Dates must be in YYYY-MM-DD format."
        }), 422

    if start_date > end_date:
        return jsonify({
            "error": "invalid_date_range",
            "message": "The from date cannot be later than the to date."
        }), 422

    start_datetime = datetime.combine(start_date, datetime.min.time())

    end_datetime = datetime.combine(
        end_date + timedelta(days=1),
        datetime.min.time()
    )

    query = (
        select(EventReport, Case)
        .join(Case, EventReport.report_id == Case.report_id)
        .where(
            EventReport.event_at >= start_datetime,
            EventReport.event_at < end_datetime
        )
    )

    results = db.session.execute(query).all()

    output = io.StringIO() #creates an in-memory text file.

    writer = csv.writer(output) #creates a CSV writer.

    writer.writerow([
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "case_status"
    ])

    for report, case in results:
        writer.writerow([
            report.event_at.isoformat(),
            report.unit_id,
            report.event_type.value,
            report.severity_estimate.value,
            case.status.value
        ])

    csv_content = output.getvalue()
    output.close()

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=regulatory_export.csv"
        }
    )