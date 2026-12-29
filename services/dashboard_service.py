from repositories.dashboard_repository import DashboardRepository


class DashboardService:

    def __init__(self):
        self.repository = DashboardRepository()

    def get_dashboard_data(self):

        return {
            "total_reports": self.repository.get_total_reports(),
            "reports_by_unit": self.repository.get_reports_by_unit(),
            "reports_by_type": self.repository.get_reports_by_type(),
            "reports_by_severity": self.repository.get_reports_by_severity(),
            "total_cases": self.repository.get_total_cases(),
            "cases_by_status": self.repository.get_cases_by_status(),
            "total_actions": self.repository.get_total_actions(),
            "actions_by_status": self.repository.get_actions_by_status(),
            "total_pattern_alerts": self.repository.get_total_pattern_alerts()
        }