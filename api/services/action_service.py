from datetime import date, datetime, timezone

from api.extensions import db
from api.repositories.action_repository import ActionRepository
from api.repositories.case_repository import CaseRepository
from api.orm_models import ActionORM
from models.enums import ActionType, CaseStatus, ActionStatus
from api.errors import (
    APIValidationError,
    ResourceNotFoundError,
    ResourceConflictError,
    APIPermissionError,
)
from uuid import UUID

class ActionService:

    def __init__(self, action_repository=None, case_repository=None):
        self.action_repository = action_repository or ActionRepository()
        self.case_repository = case_repository or CaseRepository()

    def add_action(
        self,
        case_id,
        description,
        owner,
        due_date,
        action_type_value="other",
    ):

        try:
            UUID(case_id)
        except (ValueError, TypeError, AttributeError):
            raise APIValidationError("Invalid case ID format.") from None

        try:
            action_type = ActionType(action_type_value)
        except (ValueError, TypeError):
            raise APIValidationError("Invalid action type.") from None

        if not isinstance(due_date, date) or isinstance(due_date, datetime):
            raise APIValidationError(
                "Due date must be a valid date."
            )

        if due_date < datetime.now(timezone.utc).date():
            raise APIValidationError(
                "Due date cannot be in the past."
            )

        # Validate description
        if not isinstance(description, str) or not description.strip():
            raise APIValidationError(
                "Description must be a non-empty string."
            )

        # Validate owner
        if not isinstance(owner, str) or not owner.strip():
            raise APIValidationError(
                "Owner must be a non-empty string."
            )

        owner = owner.strip()

        if len(owner) > 100:
            raise APIValidationError(
                "Owner cannot exceed 100 characters."
            )

        try:
            case = self.case_repository.get_case_by_id(case_id)

            if case is None:
                raise ResourceNotFoundError("Case not found.")

            if case.status == CaseStatus.CLOSED.value:
                raise ResourceConflictError(
                    "Cannot add actions to a closed case."
                )

            # Create action
            action = ActionORM(
                case_id=case_id,
                description=description.strip(),
                owner=owner,
                due_date=due_date,
                action_type=action_type.value,
            )

            # Update case status
            case.status = CaseStatus.ACTIONS_OPEN.value
        
            self.action_repository.save_action(action)
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return action.action_id


    def complete_action(self, action_id, owner, evidence_note):

        try:
            UUID(action_id)
        except (ValueError, TypeError, AttributeError):
            raise APIValidationError("Invalid action ID format.") from None

        # Validate owner
        if not isinstance(owner, str) or not owner.strip():
            raise APIValidationError(
                "Owner must be a non-empty string."
            )

        owner = owner.strip()

        if len(owner) > 100:
            raise APIValidationError(
                "Owner cannot exceed 100 characters."
            )

        # Validate evidence note
        if not isinstance(evidence_note, str) or not evidence_note.strip():
            raise APIValidationError(
                "Evidence note must be a non-empty string."
            )

        evidence_note = evidence_note.strip()

        try:
            action = self.action_repository.get_action_by_id(action_id)

            if action is None:
                raise ResourceNotFoundError("Action not found.")

            if action.owner != owner:
                raise APIPermissionError(
                    "Only the assigned owner can complete this action."
                )

            if action.status != ActionStatus.OPEN.value:
                raise ResourceConflictError("Only open actions can be completed.")

            case = self.case_repository.get_case_by_id(action.case_id)

            if case is None:
                raise ResourceNotFoundError("Associated case not found.")

            action.status = ActionStatus.COMPLETE.value
            action.evidence_note = evidence_note

            case_actions = self.action_repository.get_actions_by_case_id(
                action.case_id
            )

            if all(
                item.status in (
                    ActionStatus.COMPLETE.value,
                    ActionStatus.VERIFIED.value,
                )
                for item in case_actions
            ):
                case.status = CaseStatus.VERIFYING.value
            else:
                case.status = CaseStatus.ACTIONS_OPEN.value

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return action.status

    def verify_action(self, action_id, verifier_id):

        try:
            UUID(action_id)
        except (ValueError, TypeError, AttributeError):
            raise APIValidationError("Invalid action ID format.") from None

        if not isinstance(verifier_id, str) or not verifier_id.strip():
            raise APIValidationError(
                "Verifier ID must be a non-empty string."
            )

        verifier_id = verifier_id.strip()

        if len(verifier_id) > 100:
            raise APIValidationError(
                "Verifier ID cannot exceed 100 characters."
            )

        try:
            action = self.action_repository.get_action_by_id(action_id)

            if action is None:
                raise ResourceNotFoundError("Action not found.")

            if action.status != ActionStatus.COMPLETE.value:
                raise ResourceConflictError("Only completed actions can be verified.")

            if action.owner == verifier_id:
                raise APIPermissionError("The action owner cannot verify their own action.")

            action.status = ActionStatus.VERIFIED.value
            action.verified_by = verifier_id

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return action.status