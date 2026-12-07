from datetime import datetime
from uuid import UUID
from models import ActionType
from exceptions import OwnerPermissionError
# ==========================================
# MANAGE CORRECTIVE ACTIONS MENU
# ==========================================

def manage_corrective_actions_menu(services):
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
        action_service = services["action_service"]

        if choice == "1":
            print("Add Action")
            case_id = UUID(input("Enter the case_id: "))
            description = input("Enter the description: ")
            owner = input("Enter the owner: ")
            due_date = input("Due date (YYYY-MM-DD): ")
            due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
            action_types = {
                "1": "system_change",
                "2": "training",
                "3": "other",
            }
            print("Action Type")
            print("1. System Change")
            print("2. Training")
            print("3. Other")
            choice = input("Choose 1-3: ")
            if choice in action_types:
                action_type = ActionType(action_types[choice])
            else:
                print("Invalid choice.")
            try:
                action = action_service.add_action(case_id, description, owner, due_date, action_type)
                print(f"Action added {action.action_id}")
            except ValueError as e:
                print("Error: ", e)

            
        elif choice == "2":
            print("Complete Action")
            action_id = UUID(input("Enter the action_id: "))
            owner = input("Enter the user: ")
            evidence_note = input("Enter the Evidence Note: ")
            try:
                action_service.complete_action(action_id, owner, evidence_note)
                print(f"Action {action_id} completed")
            except ValueError as e:
                print("Error: ", e)
            except OwnerPermissionError as e:
                print("Error: ", e)
            
            
        elif choice == "3":
            print("Verify Action")
            action_id = UUID(input("Enter the action_id: "))
            verifier_id = input("Enter the verifier_id: ")
            try: 
                action_service.verify_action(action_id, verifier_id)
                print(f"Verified Action {action_id}")
            except ValueError as e:
                print("Error: ", e)
            except OwnerPermissionError as e:
                print("Error: ", e)
            
        elif choice == "4":
            print("Reject Action Verification")
            action_id = UUID(input("Enter the action_id: "))
            verifier_id = input("Enter the verifier_id: ")
            try:
                action_service.fail_verification(action_id, verifier_id)
            except ValueError as e:
                print("Error: ", e)
            except OwnerPermissionError as e:
                print("Error: ", e)
            
        elif choice == "5":
            print("Exiting Manage Corrective Actions...")
            break
        else:
            print("Invalid choice. Please select between 1 and 5.")