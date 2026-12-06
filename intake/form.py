from datetime import datetime
import config
from models.enums import EventType, SeverityEstimate
from models.event_report import EventReport
from intake.exceptions import ValidationError


class ReportForm:

    def __init__(self, validator, submission):
        self.validator = validator
        self.submission = submission

    def run(self) -> EventReport:
        print("ADVERSE EVENT REPORT")

        # date and time (ask again if the format is wrong)
        while True:
            text = input("Event date and time (YYYY-MM-DD HH:MM): ")
            try:
                event_at = datetime.strptime(text, "%Y-%m-%d %H:%M")
                break
            except ValueError:
                print("Wrong format. Example: 2026-12-02 14:30")

        # Asking the unit
        unit_id = input("Unit: ")

        # event type (choose a number)
        event_types = {
            "1": EventType.MEDICATION,
            "2": EventType.FALL,
            "3": EventType.PROCEDURE,
            "4": EventType.EQUIPMENT,
            "5": EventType.OTHER,
        }
        print("Event type")
        print("1. medication")
        print("2. fall")
        print("3. procedure")
        print("4. equipment")
        print("5. other")
        while True:
            choice = input("Choose 1-5: ")
            if choice in event_types:
                event_type = event_types[choice]
                break
            print("Invalid choice.")

        # high-alert medicine, only for a medication event
        high_alert = False
        if event_type == EventType.MEDICATION:
            answer = input("High-alert medicine involved? (y/n): ")
            if answer.lower() == "y":
                high_alert = True

        #severity (choose a number)
        severities = {
            "1": SeverityEstimate.NO_HARM,
            "2": SeverityEstimate.MINOR,
            "3": SeverityEstimate.MAJOR,
            "4": SeverityEstimate.DEATH,
        }
        print("Severity")
        print("1. no harm")
        print("2. minor")
        print("3. major")
        print("4. death")
        while True:
            choice = input("Choose 1-4: ")
            if choice in severities:
                severity = severities[choice]
                break
            print("Invalid choice.")

        # description (ask again if the validator rejects it)
        while True:
            narrative = input(f"Description (max {config.NARRATIVE_MAX_CHARS} characters, no patient names): ")
            try:
                self.validator.check_narrative(narrative)
                break
            except ValidationError as error:
                print("Error", error.status_code, "-", error.message)

        # anonymous or not (anonymous means no reporter ID, T-02)
        reporter_ref = None
        answer = input("Report anonymously? (y/n): ")
        if answer.lower() == "n":
            reporter_ref = input("Reporter ID for follow-up: ")

        report = EventReport(
            event_at, unit_id, event_type, severity, narrative,
            high_alert_medicine_tag=high_alert,
        )
        self.submission.submit(report, reporter_ref)
        print("Report submitted. Report ID:", report.report_id)

        return report