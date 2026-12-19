
from flask import Blueprint, request, Response

from api.services.export_service import ExportApiService


export_bp = Blueprint(
    "export",
    __name__,
    url_prefix="/api/v1"
)


@export_bp.route("/export/regulatory", methods=["GET"])
def export_regulatory():

    # 1. Read dates from the URL query parameters
    from_str = request.args.get("from")
    to_str = request.args.get("to")

    # 2. Call the service
    service = ExportApiService()

    csv_text, date_from, date_to = service.export(
        from_str,
        to_str
    )

    # 3. Build the download filename
    filename = (
        f"regulatory_export_{date_from}_{date_to}.csv"
    )

    # 4. Return CSV as a downloadable response
    return Response(
        csv_text,
        status=200,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
