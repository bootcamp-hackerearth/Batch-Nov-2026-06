from datetime import datetime
from utilities.utilities import load_reports


# ==========================================
# 8: EXPORT A CSV
# ==========================================
def export_csv_menu(services):
    regulatory_exporter = services["regulatory_exporter"]
    case_manager = services["case_manager"]
    path = "data/regulatory_export.csv"
    event_reports = load_reports()
    cases = case_manager.load_cases()
    date_from = input("Start date (YYYY-MM-DD): ")
    date_from = datetime.strptime(date_from, "%Y-%m-%d").date()
    date_to = input("End date (YYYY-MM-DD): ")
    date_to = datetime.strptime(date_to, "%Y-%m-%d").date()
    regulatory_exporter.save_csv(path, event_reports, cases, date_from = date_from, date_to = date_to )