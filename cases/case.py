import json
from uuid import UUID
from datetime import datetime

from models.case import Case
from models.event_report import EventReport
from models.enums import CaseSeverity, Priority, CaseStatus 


class CaseManager:

    def __init__(self):
        self.file_path = "data/cases.json"

    def load_cases(self) -> list[Case]:
        with open(self.file_path, "r") as file:
            cases_data = json.load(file)

        cases = []

        for data in cases_data:
            case = Case(
                case_id=UUID(data["case_id"]),
                report_id=UUID(data["report_id"]),
                severity=CaseSeverity(data["severity"]),
                priority=Priority(data["priority"]),
                status=CaseStatus(data["status"]),
                root_cause=data["root_cause"],
                opened_at=datetime.fromisoformat(data["opened_at"]),
                closed_at=datetime.fromisoformat(data["closed_at"]) if data["closed_at"] else None,
                closing_note=data["closing_note"]
            )

            cases.append(case)

        return cases

    def save_cases(self, cases: list[Case]) -> None:
        cases_data = []

        for case in cases:
            case_data = {
                "case_id": str(case.case_id),
                "report_id": str(case.report_id),
                "severity": case.severity.value,
                "priority": case.priority.value,
                "status": case.status.value,
                "root_cause": case.root_cause,
                "opened_at": case.opened_at.isoformat(),
                "closed_at": case.closed_at.isoformat() if case.closed_at else None,
                "closing_note": case.closing_note
            }

            cases_data.append(case_data)

        with open(self.file_path, "w") as file:
            json.dump(cases_data, file, indent=4)

    def add_case(self,case: Case) -> None:

        cases=self.load_cases()

        for existing_case in cases:
            if existing_case.report_id == case.report_id:
                raise ValueError("An investigation case already exists for this report")

        cases.append(case)
    
        self.save_cases(cases)

    def create_case(self, report: EventReport, severity: CaseSeverity, priority: Priority) -> Case:
        case = Case(
            report_id=report.report_id,
            severity=severity,
            priority=priority
        )

        self.add_case(case)

        return case

    def get_case(self, case_id: str) -> Case:
        cases=self.load_cases()

        for case in cases:
            if case.case_id == UUID(case_id):
                return case

        raise ValueError("Investigation case not found")

    def get_case_by_report_id(self, report_id: str) -> Case:
        cases = self.load_cases()

        for case in cases:
            if case.report_id == UUID(report_id):
                return case

        raise ValueError("No investigation case found for the given report")

    def get_cases_by_status(self, status: str) -> None:
        cases = self.load_cases()

        for case in cases:
            if case.status.value == status:
                self.print_case(case)


    def print_case(self, case: Case) -> None:
        print(f"Case ID: {case.case_id}")
        print(f"Report ID: {case.report_id}")
        print(f"Severity: {case.severity.value}")
        print(f"Priority: {case.priority.value}")
        print(f"Status: {case.status.value}")
        print(f"Root Cause: {case.root_cause}")
        print(f"Opened At: {case.opened_at}")
        print(f"Closed At: {case.closed_at if case.closed_at else 'N/A'}")
        print(f"Closing Note: {case.closing_note if case.closing_note else 'N/A'}")

    def view_all_cases(self) -> list[Case]:
        cases = self.load_cases()
        for case in cases:
            print("-" * 40)
            self.print_case(case)
            print("-" * 40)

    def view_one_case(self, report_id: str) -> None:
        case = self.get_case_by_report_id(report_id)
        self.print_case(case)

