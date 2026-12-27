from flask import Blueprint, request, Response, jsonify

from api.schemas.export_schema import (
    validate_export_dates,
    ExportRequestValidationError
)
from api.services.export_service import ExportService


export_bp = Blueprint(
    "regulatory_export",
    __name__,
    url_prefix="/api/v1/export"
)

export_service = ExportService()


@export_bp.route("/regulatory", methods=["GET"])
def regulatory_export():

    from_date = request.args.get("from")
    to_date = request.args.get("to")

    # 1. Validate date parameters
    try:
        start_datetime, end_datetime = validate_export_dates(
            from_date,
            to_date
        )

    except ExportRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    # 2. Generate CSV content
    csv_content = export_service.generate_regulatory_export(
        start_datetime,
        end_datetime
    )

    # 3. Return downloadable CSV
    return Response(
        csv_content,
        mimetype="text/csv",
        headers={
            "Content-Disposition": (
                f"attachment; filename=regulatory_export_{from_date}_to_{to_date}.csv"
            )
        }
    )