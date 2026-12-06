import pytest
import json
from uuid import UUID

from models.case import Case
from models.enums import CaseSeverity, Priority, CaseStatus

def test_load_cases(manager, case):
    cases = manager.load_cases()

    assert isinstance(cases, list)
    assert all(isinstance(item, Case) for item in cases)
    assert any(item.case_id == case.case_id for item in cases)

    loaded_case = next(item for item in cases if item.case_id == case.case_id)

    assert loaded_case.report_id == case.report_id
    assert loaded_case.severity == case.severity
    assert loaded_case.priority == case.priority
    assert loaded_case.status == case.status
    assert loaded_case.root_cause == case.root_cause
    assert loaded_case.opened_at == case.opened_at
    assert loaded_case.closed_at == case.closed_at
    assert loaded_case.closing_note == case.closing_note

def test_save_cases(manager, case):
    manager.save_cases([case])

    with open(manager.file_path, "r") as file:
        cases_data = json.load(file)

    assert len(cases_data) == 1

    saved_case = cases_data[0]

    assert saved_case["case_id"] == str(case.case_id)
    assert saved_case["report_id"] == str(case.report_id)
    assert saved_case["severity"] == case.severity.value
    assert saved_case["priority"] == case.priority.value
    assert saved_case["status"] == case.status.value
    assert saved_case["root_cause"] == case.root_cause
    assert saved_case["opened_at"] == case.opened_at.isoformat()
    assert saved_case["closed_at"] is None
    assert saved_case["closing_note"] is None

def test_create_case(manager, report):
    case = manager.create_case(
        report,
        CaseSeverity.MINOR,
        Priority.STANDARD
    )

    assert isinstance(case, Case)
    assert case.report_id == report.report_id
    assert case.severity == CaseSeverity.MINOR
    assert case.priority == Priority.STANDARD
    assert case.status == CaseStatus.OPEN

    saved_cases = manager.load_cases()
    
    assert any(item.case_id == case.case_id for item in saved_cases)

def test_get_case(manager, case):
    result = manager.get_case(str(case.case_id))

    assert isinstance(result, Case)
    assert result.case_id == case.case_id
    assert result.report_id == case.report_id

def test_get_case_not_found(manager):
    with pytest.raises(ValueError, match="Investigation case not found"):
        manager.get_case("00000000-0000-0000-0000-000000000000")

def test_get_case_by_report_id(manager, case):
    result = manager.get_case_by_report_id(str(case.report_id))

    assert isinstance(result, Case)
    assert result.report_id == case.report_id
    assert result.case_id == case.case_id

def test_get_case_by_report_id_not_found(manager):
    with pytest.raises(ValueError,match="No investigation case found for the given report"):
        manager.get_case_by_report_id("00000000-0000-0000-0000-000000000000")

def test_print_case(manager, case, capsys):
    manager.print_case(case)

    # Capture the printed output
    output = capsys.readouterr().out

    assert f"Case ID: {case.case_id}" in output
    assert f"Report ID: {case.report_id}" in output
    assert f"Severity: {case.severity.value}" in output
    assert f"Priority: {case.priority.value}" in output
    assert f"Status: {case.status.value}" in output
    assert f"Root Cause: {case.root_cause}" in output
    assert f"Opened At: {case.opened_at}" in output
    assert "Closed At: N/A" in output
    assert "Closing Note: N/A" in output


def test_get_cases_by_status(manager, case, capsys):
    manager.get_cases_by_status("open")

    output = capsys.readouterr().out

    assert str(case.case_id) in output
    assert "Status: open" in output

def test_get_cases_by_status_no_match(manager, case, capsys):
    manager.get_cases_by_status("closed")

    output = capsys.readouterr().out

    assert str(case.case_id) not in output