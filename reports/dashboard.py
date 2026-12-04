from collections import Counter
from models.event_report import EventReport
from models.case import Case
from exceptions import DuplicateCaseError

class Dashboard:

    def by_unit(self, reports:list[EventReport]) -> Counter[str]:
        units = [r.unit_id for r in reports]
        result = Counter(units)
        return result

    def by_type(self, reports:list[EventReport]) -> Counter[str]:
        types = [r.event_type.value for r in reports]
        result = Counter(types)
        return result

    def by_severity(self, reports: list[EventReport], cases: list[Case],) -> Counter[str]:
        case_by_report = {}

        for case in cases:
            if case.report_id in case_by_report:
                raise DuplicateCaseError(f"More than one case exists for report {case.report_id}")

            case_by_report[case.report_id] = case

        severities = []

        for report in reports:
            case = case_by_report.get(report.report_id)

            if case is None:
                severities.append("unknown")
            else:
                severities.append(case.severity.value)

        return Counter(severities)


    def summary(self, reports: list[EventReport], cases: list[Case],) -> dict[str, Counter[str]]:
        return {
            "by_unit": self.by_unit(reports),
            "by_type": self.by_type(reports),
            "by_severity": self.by_severity(reports, cases),
        }


    def print_summary(self, reports: list[EventReport], cases: list[Case]) -> None:
        result = self.summary(reports, cases)

        print("\n========== EVENT DASHBOARD ==========")

        sections = [
            ("By Unit", result["by_unit"]),
            ("By Event Type", result["by_type"]),
            ("By Severity", result["by_severity"]),
        ]

        for title, counts in sections:
            print(f"\n{title}")
            print("-" * 36)

            if not counts:
                print("No data")
                continue

            for name, count in sorted(counts.items()):
                print(f"{name:<25} {count:>5}")

        print("\n=====================================")