from datetime import datetime
import json
from uuid import UUID
from models.enums import SeverityEstimate, EventType

from models.case import Case
from models.event_report import EventReport

def load_name_list(file_path):
    """Load the name list from a JSON file."""
    try:
        with open(file_path, 'r') as file:
            name_list = json.load(file)
        return name_list
    except FileNotFoundError:
        print(f"Error: The file {file_path} was not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: The file {file_path} is not a valid JSON file.")
        return []

def load_reports() -> list[EventReport]:
    file_path = "data/reports.json"

    with open(file_path, "r") as file:
        reports_data = json.load(file)

    reports = []

    for data in reports_data:
        report = EventReport(
            event_at=datetime.fromisoformat(data["event_at"]),
            unit_id=data["unit_id"],
            event_type=EventType(data["event_type"]),
            severity_estimate=SeverityEstimate(data["severity_estimate"]),
            narrative=data["narrative"],
            report_id=UUID(data["report_id"]),
            submitted_at=datetime.fromisoformat(data["submitted_at"]),
            high_alert_medicine_tag=data["high_alert_medicine_tag"]
        )

        reports.append(report)

    return reports

def display_report_counts(title: str, data: dict) -> None:
    print("\n" + "=" * 45)
    print(f"{title:^45}")
    print("=" * 45)

    print(f"{'Category':<30} {'Report Count':>12}")
    print("-" * 45)

    for category, count in data.items():
        print(f"{category:<30} {count:>12}")

    print("=" * 45)