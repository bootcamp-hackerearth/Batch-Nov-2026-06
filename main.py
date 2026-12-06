from cases.action_service import ActionService
from cases.case import CaseManager
from cases.closing_rules import ClosingRules
from cases.investigation import InvestigationManager
from intake.form import ReportForm
from intake.submission import ReportSubmission
from intake.validation import ReportValidator
from reports.dashboard import Dashboard
from reports.export import RegulatoryExporter
from repositories.repository import Repository
from triage.rules import TriageRules
from utilities.utilities import load_name_list, load_reports
from datetime import datetime, timezone
from exceptions import CaseClosedError, CaseNotClosableError, DuplicateCaseError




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
        "regulatory_exporter" : regulatory_exporter
    }
    

# ==========================================
# 1. SUBMIT ADVERSE EVENT REPORT
# ==========================================

def submit_report_menu(services):
    report_form = services["report_form"]
    report = report_form.run()
    print("\n")

    triage_rules = services["triage_rules"]
    case_severity, priority = triage_rules.determine_triage(report)
    print(f"Triage Result: Case Severity - {case_severity.name}, Priority - {priority.name}")
    print("\n")

    try:
        case_manager = services["case_manager"]
        new_case = case_manager.create_case(report, case_severity, priority)
        print(f"New case created with ID: {new_case.case_id}")
        print("\n")
        triage_rules.escalate_case(new_case)
    except Exception as e:
        print(f"Error creating case: {e}")
    


# ==========================================
# 2. INVESTIGATE A CASE
# ==========================================
def investigate_case_menu(services):
    investigation_manager = services["investigation_manager"]
    case_id = input("Enter Case ID to investigate: ")
    categories = {
        "1": "People",
        "2": "Process",
        "3": "Equipment",
        "4": "Environment",
    }
    while True:
        print("Category")
        print("1. people")
        print("2. process")
        print("3. equipment")
        print("4. environment")
        print("5. exit")
        choice = input("Choose 1-5: ")
        if choice in categories:
            category = categories[choice]
            detail = input(f"Enter details for {category}: ")
            investigation = investigation_manager.update_case(case_id, category.lower(), detail)
        elif choice == "5":
            print("Exiting investigation menu.")
            break
        else:
            print("Invalid choice.")
    print("Added/Updated root cause details for the case.")

# ==========================================
# 4. CLOSE A CASE
# ==========================================
def close_case_menu(services):
    closing_rules = services["closing_rules"]
    case_manager = services["case_manager"]
    action_service = services["action_service"]
    case_id = input("Enter Case ID to close: ")
    case = case_manager.get_case(case_id)
    action = action_service.get_actions_by_case(case_id)
    closing_note = input("Enter closing note: ")
    now = datetime.now(timezone.utc)
    try:
        closing_rules.close_case(case, action, closing_note = closing_note, now = now)
        print(f"Case {case_id} closed successfully with closing note: {closing_note}")
    except CaseNotClosableError as e:
        print(f"Case cannot be closed: {e}")
        return
    except CaseClosedError as e:
        print(f"Error during case closing: {e}")
        return
    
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
    print("5. View Pattern Alerts")
    print("6. View Dashboard")
    print("7. View Records")
    print("8. Export Event Reports")
    print("9. Exit")

    print("=" * 50)

# ==========================================
# MANAGE CORRECTIVE ACTIONS MENU
# ==========================================

def manage_corrective_actions_menu():
    while True:
        print("\n" + "=" * 50)
        print("       Manage Corrective Actions")
        print("=" * 50)
        print("1. Add Action")
        print("2. Complete Action")
        print("3. Verify Action")
        print("4. Reject Action Verification")
        print("5. Exit")
        print("=" * 50)

        choice = input("Enter your choice (1-5): ").strip()
        if choice == "1":
            print("Add Action")
            # Implement add action functionality here
        elif choice == "2":
            print("Complete Action")
            # Implement complete action functionality here
        elif choice == "3":
            print("Verify Action")
            # Implement verify action functionality here
        elif choice == "4":
            print("Reject Action Verification")
            # Implement reject action verification functionality here
        elif choice == "5":
            print("Exiting Manage Corrective Actions...")
            break
        else:
            print("Invalid choice. Please select between 1 and 5.")

# ==========================================
# PATTERN ALERTS MENU
# ==========================================

def view_pattern_alerts_menu():
    while True:
        print("\n" + "=" * 50)
        print("       View Pattern Alerts")
        print("=" * 50)
        print("1. View All Pattern Alerts")
        print("2. View Linked Pattern Alerts")
        print("3. Review Pattern Alerts")
        print("4. Exit")
        print("=" * 50)

        choice = input("Enter your choice (1-4): ").strip()
        if choice == "1":
            print("View All Pattern Alerts")
            # Implement view all pattern alerts functionality here
        elif choice == "2":
            print("View Linked Pattern Alerts")
            # Implement view linked pattern alerts functionality here
        elif choice == "3":
            print("Review Pattern Alerts")
            # Implement review pattern alerts functionality here
        elif choice == "4":
            print("Exiting View Pattern Alerts...")
            break
        else:
            print("Invalid choice. Please select between 1 and 4.")

# ==========================================
# VIEW DASHBOARD MENU
# ==========================================

def view_dashboard_menu(services):
    while True:
        print("\n" + "=" * 50)
        print("       View Dashboard")
        print("=" * 50)
        print("1. View Report Count By Unit")
        print("2. View Report Count By Event Type")
        print("3. View Report Count By Severity")
        print("4. Summary")
        print("5. Exit")
        print("=" * 50)

        choice = input("Enter your choice (1-5): ").strip()
        dashboard = services["dashboard"]
        case_manager = services["case_manager"]
        

        if choice == "1":
            print("View Report Count By Unit")
            event_reports = load_reports()
            reports = dashboard.by_unit(event_reports)
            print("\n" + "=" * 45)
            print("             EVENT DASHBOARD")
            print("=" * 45)

            print(f"{'Unit':<30} {'Report Count':>12}")
            print("-" * 45)

            for unit, count in reports.items():
                print(f"{unit:<30} {count:>12}")

            print("=" * 45)
            
        elif choice == "2":
            print("View Report Count By Event Type")
            event_reports = load_reports()
            reports = dashboard.by_type(event_reports)
            print("\n" + "=" * 45)
            print("             EVENT DASHBOARD")
            print("=" * 45)

            print(f"{'Event type':<30} {'Report Count':>12}")
            print("-" * 45)

            for event_type, count in reports.items():
                print(f"{event_type:<30} {count:>12}")

            print("=" * 45)

            
        elif choice == "3":
            print("View Report Count By Severity")
            event_reports = load_reports()
            cases = case_manager.load_cases()
            try:
                reports = dashboard.by_severity(event_reports, cases)
            except DuplicateCaseError as e:
                print("Error: ", e)
            print("\n" + "=" * 45)
            print("             EVENT DASHBOARD")
            print("=" * 45)

            print(f"{'Severity':<30} {'Report Count':>12}")
            print("-" * 45)

            for severity, count in reports.items():
                print(f"{severity:<30} {count:>12}")

            print("=" * 45)

        elif choice == "4":
            print("Summary")
            event_reports = load_reports()
            cases = case_manager.load_cases()
            dashboard.print_summary(event_reports, cases)

        elif choice == "5":
            print("Exiting View Dashboard...")
            break
        else:
            print("Invalid choice. Please select between 1 and 5.")

# ==========================================
# VIEW RECORDS MENU
# ==========================================

def view_records_menu(services):
    while True:
        print("\n" + "=" * 50)
        print("       View Records")
        print("=" * 50)
        print("1. View All Event Reports")
        print("2. View Report by Report ID")
        print("3. View All Cases")
        print("4. View Cases by Report ID")
        print("5. View Cases by Case Status")
        print("6. View Actions By Case")
        print("7. Exit")
        print("=" * 50)

        submission = services["submission"]
        case_manager = services["case_manager"]

        choice = input("Enter your choice (1-7): ").strip()
        if choice == "1":
            print("\nEvent Reports\n")
            submission.show_all()

        elif choice == "2":
            report_id = input("Enter Report ID: ").strip()
            print("\nEvent Report for Report ID:\n", report_id)
            submission.show_one(report_id)

        elif choice == "3":
            print("\nInvestigation Cases\n")
            case_manager.view_all_cases()
            
        elif choice == "4":
            report_id = input("Enter Report ID: ").strip()
            print("\nInvestigation Case for Report ID: ", report_id)
            print("\n")
            case_manager.view_one_case(report_id)
            
        elif choice == "5":
            status_input = input("Enter Case Status (open, investigating, actions_open, verifying, closed): ").strip().lower()
            print("\nInvestigation Cases with Status: ", status_input)
            case_manager.get_cases_by_status(status_input)
           
        elif choice == "6":
            print("View Actions By Case")
            

        elif choice == "7":
            print("Exiting View Records...")
            break
        else:
            print("Invalid choice. Please select between 1 and 7.")

        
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
            manage_corrective_actions_menu()

        elif choice == "4":
            print("\nClosing a Case")
            close_case_menu(services)

        elif choice == "5":
            view_pattern_alerts_menu()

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
