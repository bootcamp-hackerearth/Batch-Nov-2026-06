from flask import Blueprint, jsonify

from services.dashboard_service import DashboardService


dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/v1")

dashboard_service = DashboardService()


# API: View dashboard statistics
@dashboard_bp.route("/dashboard", methods=["GET"])
def get_dashboard():

    dashboard_data = dashboard_service.get_dashboard_data()

    return jsonify(dashboard_data), 200