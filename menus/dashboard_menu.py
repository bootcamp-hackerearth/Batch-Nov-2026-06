from utilities.utilities import load_reports, display_report_counts
from exceptions import DuplicateCaseError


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
            display_report_counts("REPORTS BY UNIT", reports)
            
        elif choice == "2":
            print("View Report Count By Event Type")
            event_reports = load_reports()
            reports = dashboard.by_type(event_reports)
            display_report_counts("REPORTS BY EVENT TYPE", reports)
            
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