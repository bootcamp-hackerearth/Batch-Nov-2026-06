
from datetime import datetime, timezone

from exceptions import CaseNotFoundError, CaseNotClosableError

from cases.closing_rules import ClosingRules

from api.repositories.case_persistence import CasePersistence
from api.repositories.action_persistence import ActionPersistence
from api.mappers.case_mapper import case_from_row


class CaseCloseService:

    def __init__(self):
        self.case_persistence = CasePersistence()
        self.action_persistence = ActionPersistence()
        self.closing_rules = ClosingRules()

    def close(self, case_id, closing_note):

        # 1. Find the case in MySQL
        row = self.case_persistence.get_case(case_id)

        if row is None:
            raise CaseNotFoundError("Case not found.")

        # 2. Convert database row into Case dataclass
        case = case_from_row(row)

        # 3. Get all actions belonging to this case
        actions = self.action_persistence.get_actions_for_case(case_id)

        # 4. Validate closing note type
        if not isinstance(closing_note, str):
            raise CaseNotClosableError("Closing note is required.")

        # 5. Get current UTC time
        now = datetime.now(timezone.utc)

        # 6. Apply existing closing business rules
        self.closing_rules.close_case(
            case,
            actions,
            closing_note=closing_note,
            now=now
        )

        # 7. Save updated case in MySQL
        self.case_persistence.save_case(case)

        return case
