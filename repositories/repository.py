
import json
from pathlib import Path
from dataclasses import asdict
from datetime import date, datetime
from uuid import UUID

from models.case import Case
from models.action import Action
from models.enums import (
    ActionStatus,
    ActionType,
    AlertStatus,
    CaseSeverity,
    CaseStatus,
    EventType,
    Priority,
    SeverityEstimate,
)
from models.pattern_alert import PatternAlert
from models.event_report import EventReport

class Repository:

    def __init__(self):
        self.actions_file = Path("data/actions.json")
        self.cases_file = Path("data/cases.json")
        self.reports_file = Path("data/reports.json")
        self.pattern_alerts_file = Path("data/pattern_alerts.json")

        # Create the data directory if it doesn't exist
        self.actions_file.parent.mkdir(parents=True, exist_ok=True)

    # ---------------- ACTION METHODS ----------------

    def load_actions(self) -> list[Action]:

        if not self.actions_file.exists():
            return []

        with open(self.actions_file, "r") as file:
            data = json.load(file)

        actions = []

        for item in data:
            item["action_id"] = UUID(item["action_id"])
            item["case_id"] = UUID(item["case_id"])
            item["due_date"] = date.fromisoformat(item["due_date"])
            item["status"] = ActionStatus(item["status"])
            item["action_type"] = ActionType(item["action_type"])

            actions.append(Action(**item))

        return actions

    def save_actions(self, actions: list[Action]):

        data = []

        for action in actions:
            item = asdict(action)

            item["action_id"] = str(item["action_id"])
            item["case_id"] = str(item["case_id"])
            item["due_date"] = item["due_date"].isoformat()

            data.append(item)

        with open(self.actions_file, "w") as file:
            json.dump(data, file, indent=4)

    def get_action(self, action_id: UUID) -> Action | None:

        actions = self.load_actions()

        for action in actions:
            if action.action_id == action_id:
                return action

        return None

    # ---------------- CASE METHODS ----------------

    def load_cases(self) -> list[Case]:

        if not self.cases_file.exists():
            return []

        with open(self.cases_file, "r") as file:
            data = json.load(file)

        cases = []

        for item in data:
            item["case_id"] = UUID(item["case_id"])
            item["report_id"] = UUID(item["report_id"])

            item["severity"] = CaseSeverity(item["severity"])
            item["priority"] = Priority(item["priority"])
            item["status"] = CaseStatus(item["status"])

            item["opened_at"] = datetime.fromisoformat(
                item["opened_at"]
            )

            if item["closed_at"] is not None:
                item["closed_at"] = datetime.fromisoformat(
                    item["closed_at"]
                )

            cases.append(Case(**item))

        return cases

    def save_cases(self, cases: list[Case]):

        data = []

        for case in cases:
            item = asdict(case)

            item["case_id"] = str(item["case_id"])
            item["report_id"] = str(item["report_id"])

            item["severity"] = item["severity"].value
            item["priority"] = item["priority"].value
            item["status"] = item["status"].value

            item["opened_at"] = item["opened_at"].isoformat()

            if item["closed_at"] is not None:
                item["closed_at"] = item["closed_at"].isoformat()

            data.append(item)

        with open(self.cases_file, "w") as file:
            json.dump(data, file, indent=4)

    def get_case(self, case_id: UUID) -> Case | None:

        cases = self.load_cases()

        for case in cases:
            if case.case_id == case_id:
                return case

        return None

    def load_reports(self):

        if not self.reports_file.exists():
            return []

        with open(self.reports_file, "r") as file:
            data = json.load(file)

        return [
            EventReport(
                event_at=datetime.fromisoformat(item["event_at"]),
                unit_id=item["unit_id"],
                event_type=EventType(item["event_type"]),
                severity_estimate=SeverityEstimate(item["severity_estimate"]),
                narrative=item["narrative"],
                report_id=UUID(item["report_id"]),
                submitted_at=datetime.fromisoformat(item["submitted_at"]),
                high_alert_medicine_tag=item["high_alert_medicine_tag"]
            )
            for item in data
        ]


    def load_pattern_alerts(self):

        if not self.pattern_alerts_file.exists():
            return []

        with open(self.pattern_alerts_file, "r") as file:
            data = json.load(file)

        return [
            PatternAlert(
                alert_id=UUID(item["alert_id"]),
                unit_id=item["unit_id"],
                event_type=EventType(item["event_type"]),
                window_start=date.fromisoformat(item["window_start"]),
                window_end=date.fromisoformat(item["window_end"]),
                report_ids=[
                    UUID(report_id) for report_id in item["report_ids"]
                ],
                status=AlertStatus(item["status"])
            )
            for item in data
        ]

    def save_pattern_alerts(self, alerts):

        data = []

        for alert in alerts:
            data.append({
                "alert_id": str(alert.alert_id),
                "unit_id": alert.unit_id,
                "event_type": alert.event_type.value,
                "window_start": alert.window_start.isoformat(),
                "window_end": alert.window_end.isoformat(),
                "report_ids": [
                    str(report_id) for report_id in alert.report_ids
                ],
                "status": alert.status.value
            })

        with open(self.pattern_alerts_file, "w") as file:
            json.dump(data, file, indent=4)

        