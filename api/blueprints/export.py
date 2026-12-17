from datetime import date

from flask import Blueprint, request, jsonify, Response

from api.services.export_service import ExportService
from exceptions import InvalidDateRangeError

export_bp = Blueprint("export", __name__)

export_service = ExportService()


@export_bp.route("/export/regulatory", methods=["GET"])
def export_regulatory():
    date_from = request.args.get("from")
    date_to = request.args.get("to")

    if not date_from or not date_to:
        return jsonify({
            "error": "missing_date_range",
            "message": "Both from and to dates are required."
        }), 400

    try:
        parsed_date_from = date.fromisoformat(date_from)
        parsed_date_to = date.fromisoformat(date_to)

    except ValueError:
        return jsonify({
            "error": "invalid_date_format",
            "message": "Dates must use YYYY-MM-DD format."
        }), 400

    try:
        csv_content = export_service.export_csv(
            parsed_date_from,
            parsed_date_to,
        )

        # sending generated csv to client as downloadable file
        return Response(
            csv_content,
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    "attachment; filename=regulatory_export.csv"
            },
        )

    except InvalidDateRangeError as error:
        return jsonify({
            "error": "invalid_date_range",
            "message": str(error)
        }), 400

    except LookupError as error:
        return jsonify({
            "error": "missing_case",
            "message": str(error)
        }), 500
