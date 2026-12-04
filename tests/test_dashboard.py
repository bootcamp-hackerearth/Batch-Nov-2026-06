from collections import Counter

from reports.dashboard import Dashboard
from models.case import Case
from models.enums import EventType , CaseSeverity , Priority

from exceptions import DuplicateCaseError

import pytest

def test_by_unit_counts_reports(make_report):
    reports = [
        make_report(unit_id="unit-4"),
        make_report(unit_id="unit-4"),
        make_report(unit_id="unit-2"),
    ]

    assert Dashboard().by_unit(reports) == Counter({
        "unit-4": 2,
        "unit-2": 1,
    })

def test_by_type_counts_reports(make_report):
    reports = [
        make_report(event_type=EventType.FALL),
        make_report(event_type=EventType.FALL),
        make_report(event_type=EventType.MEDICATION),
    ]

    assert Dashboard().by_type(reports) == Counter({
        "fall": 2,
        "medication": 1,
    })


def test_by_severity_counts_cases(make_report):
    report1 = make_report()
    report2 = make_report()

    cases = [
        Case(
            report_id=report1.report_id,
            severity=CaseSeverity.MAJOR,
            priority=Priority.STANDARD,
        ),
        Case(
            report_id=report2.report_id,
            severity=CaseSeverity.MINOR,
            priority=Priority.HIGH,
        ),
    ]

    assert Dashboard().by_severity([report1, report2], cases) == Counter({"major": 1, "minor": 1})


def test_summary(make_report):
    
    report1 = make_report(unit_id="unit-1", event_type=EventType.FALL)
    report2 = make_report(unit_id="unit-1", event_type=EventType.MEDICATION)
    report3 = make_report(unit_id="unit-2", event_type=EventType.FALL)

    reports = [report1, report2, report3]
    cases = []  

    dashboard = Dashboard()
    result = dashboard.summary(reports, cases)

    print(result)

    assert result == {
        "by_unit": Counter({"unit-1": 2, "unit-2": 1}),
        "by_type": Counter({"fall": 2, "medication": 1}),
        "by_severity": Counter({"unknown": 3}),
    }


def test_print_summary(make_report):
    reports = [
        make_report(unit_id="unit-1", event_type=EventType.FALL),
        make_report(unit_id="unit-1", event_type=EventType.MEDICATION),
        make_report(unit_id="unit-2", event_type=EventType.FALL),
    ]

    dashboard = Dashboard()
    dashboard.print_summary(reports, cases=[])



def test_by_severity_raises_error_for_duplicate_cases(make_report):
    report = make_report()

    case1 = Case(
        report_id=report.report_id,
        severity=CaseSeverity.MINOR,
        priority=Priority.STANDARD,
    )

    case2 = Case(
        report_id=report.report_id,
        severity=CaseSeverity.MAJOR,
        priority=Priority.HIGH,
    )

    cases = [case1, case2]

    with pytest.raises(DuplicateCaseError):
        Dashboard().by_severity([report], cases)