from datetime import datetime, timezone
from exceptions import CaseClosedError, CaseNotClosableError
from uuid import UUID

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
    action = action_service.get_actions_by_case(UUID(case_id))
    closing_note = input("Enter closing note: ")
    now = datetime.now(timezone.utc)
    try:
        case = closing_rules.close_case(case, action, closing_note = closing_note, now = now)
        print(f"Case {case_id} closed successfully with closing note: {closing_note}")
        case_manager.closure_update(case)
    except CaseNotClosableError as e:
        print(f"Case cannot be closed: {e}")
        return
    except CaseClosedError as e:
        print(f"Error during case closing: {e}")
        return
    