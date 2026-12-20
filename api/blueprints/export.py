
import csv
import io
from datetime import date, timedelta

from flask import Blueprint, request, jsonify, Response

from api.orm_models import EventReport as EventReportDB, CaseRecord


export_bp = Blueprint("export", __name__, url_prefix="/api/v1")


# API 9: Export regulatory report
@export_bp.route("/export/regulatory", methods=["GET"])
def export_regulatory_report():

    from_value = request.args.get("from")
    to_value = request.args.get("to")

    try:
        date_from = date.fromisoformat(from_value)
        date_to = date.fromisoformat(to_value)
    except (ValueError, TypeError):
        return jsonify({
            "error": "validation_error",
            "message": "Both dates are required in YYYY-MM-DD format."
        }), 422

    if date_from > date_to:
        return jsonify({
            "error": "validation_error",
            "message": "From date cannot be after to date."
        }), 422

    reports = EventReportDB.query.filter(
        EventReportDB.event_at >= date_from,
        EventReportDB.event_at < date_to + timedelta(days=1)
    ).all()

    cases = CaseRecord.query.all()

    cases_by_report_id = {}

    for case in cases:
        if case.report_id in cases_by_report_id:
            return jsonify({
                "error": "duplicate_case",
                "message": f"Multiple cases found for report {case.report_id}."
            }), 422

        cases_by_report_id[case.report_id] = case

    rows = []

    for report in reports:

        case = cases_by_report_id.get(report.report_id)

        rows.append({
            "event_date": report.event_at.date().isoformat(),
            "unit": report.unit_id,
            "type": report.event_type,
            "severity": case.severity if case else "unknown",
            "case_status": case.status if case else "unknown"
        })

    rows.sort(key=lambda row: row["event_date"])

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=[
            "event_date",
            "unit",
            "type",
            "severity",
            "case_status"
        ],
        lineterminator="\n"
    )

    writer.writeheader()
    writer.writerows(rows)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=regulatory_report.csv"
        }
    )
