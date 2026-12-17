
from exceptions import CaseClosedError , CaseNotFoundError

from models.case import Case
from models.enums import CaseStatus

from api.mappers.case_mapper import case_from_row
from api.repositories.case_persistence import CasePersistence


class InvestigationApiService:

    def __init__(self):
        self.persistence = CasePersistence()

    def save(self, case_id, root_cause):

        # 1. Find the case in MySQL
        row = self.persistence.get_case(case_id)

        if row is None:
            raise CaseNotFoundError("Investigation case not found.")

        # 2. Convert ORM row into Sprint 1 Case dataclass
        case = case_from_row(row)

        # 3. Do not allow investigation on a closed case
        if case.status == CaseStatus.CLOSED:
            raise CaseClosedError("Cannot investigate a closed case.")

        # 4. Update root cause
        case.root_cause.update(root_cause)

        # 5. Move OPEN case to INVESTIGATING
        if case.status == CaseStatus.OPEN:
            case.status = CaseStatus.INVESTIGATING

        # 6. Save changes to MySQL
        self.persistence.save_case(case)

        return case
