import json
from uuid import UUID

from cases.case import CaseManager
from models.enums import CaseStatus

class InvestigationManager:

    def __init__(self, case_manager: CaseManager):
        self.case_manager = case_manager

    def update_case(self, case_id: str, category: str, detail: str) -> bool:

            valid_categories = ("people", "process", "equipment", "environment")

            if category not in valid_categories:
                raise ValueError("Invalid root cause category")

            cases=self.case_manager.load_cases()

            for case in cases:        
                if case.case_id == UUID(case_id):
                    case.root_cause[category] = detail

                    if case.status == CaseStatus.OPEN:
                        case.status = CaseStatus.INVESTIGATING

                    self.case_manager.save_cases(cases)

                    return True

            raise ValueError("Investigation case not found")