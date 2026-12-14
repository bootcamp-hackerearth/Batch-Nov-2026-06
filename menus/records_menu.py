from uuid import UUID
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
        print("6. View Actions By Case ID")
        print("7. Exit")
        print("=" * 50)

        submission = services["submission"]
        case_manager = services["case_manager"]
        action_service = services["action_service"]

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
            print("View Actions By Case ID")
            case_id = UUID(input("Enter Case_id: "))
            action_service.view_actions_by_case(case_id)

        elif choice == "7":
            print("Exiting View Records...")
            break
        else:
            print("Invalid choice. Please select between 1 and 7.")