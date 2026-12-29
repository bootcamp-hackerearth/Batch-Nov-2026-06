from flask import Blueprint, request, jsonify, Response

from services.export_service import ExportService


export_bp = Blueprint("export", __name__, url_prefix="/api/v1")

export_service = ExportService()


# API 9: Export regulatory report
@export_bp.route("/export/regulatory", methods=["GET"])
def export_regulatory_report():

    from_value = request.args.get("from")
    to_value = request.args.get("to")

    result, status_code = export_service.generate_regulatory_report(
        from_value,
        to_value
    )

    if status_code != 200:
        return jsonify(result), status_code

    return Response(
        result,
        mimetype="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=regulatory_report.csv"
        }
    )