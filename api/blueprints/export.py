from datetime import date

from flask import Blueprint, request, jsonify, Response

from api.services.export_service import ExportService
from api.errors import InvalidRequestError

export_bp = Blueprint("export", __name__)

export_service = ExportService()


@export_bp.route("/export/regulatory", methods=["GET"])
def export_regulatory():
    date_from = request.args.get("from")
    date_to = request.args.get("to")

    if not date_from or not date_to:
        raise InvalidRequestError(
            "Both from and to dates are required."
        )

    try:
        parsed_date_from = date.fromisoformat(date_from)
        parsed_date_to = date.fromisoformat(date_to)

    except ValueError:
        raise InvalidRequestError(
            "Dates must use YYYY-MM-DD format."
        ) from None

    csv_content = export_service.export_csv(
        parsed_date_from,
        parsed_date_to,
    )

    return Response(
        csv_content,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=regulatory_export.csv"
        },
    )
