from cases import ActionService, CaseManager, ClosingRules, InvestigationManager, ActionService
from intake import ReportForm, ReportSubmission, ReportValidator
from reports import Dashboard, RegulatoryExporter
from repositories import Repository
from triage import TriageRules
from utilities.utilities import load_name_list
from patterns.detect import PatternDetectionService
from menus.records_menu import view_records_menu
from menus import (
    submit_report_menu,
    investigate_case_menu, 
    close_case_menu, 
    export_csv_menu, 
    manage_corrective_actions_menu, 
    view_pattern_alerts_menu, 
    view_dashboard_menu
)
 


def initialize_services():

    name_list = load_name_list('data/name_list.json')
    validator = ReportValidator(name_list)
    submission = ReportSubmission(validator)

    report_form = ReportForm(
        validator,
        submission
    )

    triage_rules = TriageRules()
    case_manager = CaseManager()
    investigation_manager = InvestigationManager(case_manager)
    closing_rules = ClosingRules()
    repository = Repository()
    action_service = ActionService(repository)
    dashboard = Dashboard()
    regulatory_exporter = RegulatoryExporter()
    pattern_detection_service = PatternDetectionService(repository)

    return {
        "validator": validator,
        "submission": submission,
        "report_form": report_form,
        "triage_rules": triage_rules,
        "case_manager": case_manager,
        "investigation_manager": investigation_manager,
        "closing_rules": closing_rules,
        "action_service": action_service,
        "dashboard": dashboard,
        "regulatory_exporter" : regulatory_exporter,
        "pattern_detection_service" : pattern_detection_service,

    }
    
# ==========================================
# MAIN MENU
# ==========================================

def main_menu():

    print("\n" + "=" * 50)
    print("       ADVERSE EVENT REPORTING SYSTEM")
    print("=" * 50)

    print("1. Submit Adverse Event Report")
    print("2. Investigate a Case")
    print("3. Manage Corrective Actions")
    print("4. Close a Case")
    print("5. Pattern Alerts")
    print("6. View Dashboard")
    print("7. View Records")
    print("8. Export Event Reports")
    print("9. Exit")

    print("=" * 50)

# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    services = initialize_services()


    while True:

        main_menu()

        choice = input("\nEnter your choice (1-9): ").strip()

        if choice == "1":
            submit_report_menu(services)

        elif choice == "2":
            print("\nAdd/Update Root Cause")
            investigate_case_menu(services)

        elif choice == "3":
            manage_corrective_actions_menu(services)

        elif choice == "4":
            print("\nClosing a Case")
            close_case_menu(services)

        elif choice == "5":
            view_pattern_alerts_menu(services)

        elif choice == "6":
            view_dashboard_menu(services)

        elif choice == "7":
            view_records_menu(services)

        elif choice == "8":
            print("\nExport As CSV")
            export_csv_menu(services)

        elif choice == "9":
            print("\nExiting Adverse Event Reporting System...")
            break

        else:
            print("\nInvalid choice. Please select between 1 and 9.")


if __name__ == "__main__":
    main()
