from datetime import date, datetime, timezone
from uuid import uuid4
from api.orm_models import ActionRecord
from repositories.case_repository import CaseRepository
from models.enums import ActionStatus, ActionType
class CaseService:
    def __init__(self):
        self.repository = CaseRepository()
    # API 2: Get and filter all cases
    def get_cases(self, status=None, priority=None):
        return self.repository.get_cases(status, priority)
     
    # API: Get complete case details
    def get_case_details(self, case_id):
        case = self.repository.get_case(case_id)
        if case is None:
            raise LookupError("Case not found.")
        report = self.repository.get_report(case.report_id)
        actions = self.repository.get_actions(case_id)
        return case, report, actions
    
    # API 3: Update case investigation
    def update_investigation(self, case_id, data):
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        category = data.get("category")
        detail = data.get("detail")
        valid_categories = ("people", "process", "equipment", "environment")

        if category not in valid_categories:
            raise ValueError("Invalid root cause category.")
        if not isinstance(detail, str) or not detail.strip():
            raise ValueError("Investigation detail must be a non-empty string.")
        case = self.repository.get_case(case_id)
        if case is None:
            raise LookupError("Investigation case not found.")
        
        # Update the selected root cause category
        case.root_cause = {
            **case.root_cause,
            category: detail.strip()
        }

        # Move an open case to investigating
        if case.status == "open":
            case.status = "investigating"
        return self.repository.save_case(case)

    
    # API 4: Create a corrective action
    def create_action(self, case_id, data):
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        description = data.get("description")
        owner = data.get("owner")
        due_date_value = data.get("due_date")
        action_type_value = data.get("action_type", "other")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Description is required.")
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Owner is required.")
        
        # Validate the due date format
        try:
            due_date = date.fromisoformat(due_date_value)
        except (ValueError, TypeError):
            raise ValueError("Due date must use YYYY-MM-DD format.")
        if due_date < date.today():
            raise ValueError("Due date cannot be in the past.")
        
        # Validate the corrective action type
        try:
            action_type = ActionType(action_type_value)
        except (ValueError, TypeError):
            raise ValueError("Invalid action type.")
        
        case = self.repository.get_case(case_id)
        if case is None:
            raise LookupError("Case not found.")
        if case.status == "closed":
            raise ValueError("Cannot add actions to a closed case.")
        
        # Create the corrective action record
        action = ActionRecord(
            action_id=str(uuid4()),
            case_id=case_id,
            description=description.strip(),
            owner=owner.strip(),
            due_date=due_date,
            action_type=action_type.value,
            status=ActionStatus.OPEN.value
        )
        # Update the case status when an action is created
        case.status = "actions_open"
        return self.repository.save_action(action, case)

    
    # API 7: Close a case
    def close_case(self, case_id, data):
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        closing_note = data.get("closing_note")
        if not isinstance(closing_note, str) or not closing_note.strip():
            raise ValueError("Closing note cannot be blank.")
        
        case = self.repository.get_case(case_id)
        if case is None:
            raise LookupError("Case not found.")
        if case.status == "closed":
            raise ValueError("Case is already closed.")
        if case.status != "verifying":
            raise ValueError("Case must be in verifying status.")

        
        # Ensure at least one action exists and all actions are verified
        actions = self.repository.get_actions(case_id)
        if not actions:
            raise ValueError("Case must have at least one action.")
        if any(action.status != ActionStatus.VERIFIED.value for action in actions):
            raise ValueError("All actions must be verified.")
        
        # Close the case and save the closing information
        case.closing_note = closing_note.strip()
        case.closed_at = datetime.now(timezone.utc)
        case.status = "closed"
        return self.repository.save_case(case)