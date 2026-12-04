import pytest
import json
from uuid import UUID

from models.case import Case
from models.enums import CaseSeverity, Priority, CaseStatus

def test_load_cases(manager):
    cases = manager.load_cases()

    assert isinstance(cases, list) #check if the result is a list
    assert all(isinstance(item, Case) for item in cases) #check if all items in the list are instances of the Case class

def test_save_cases(manager, case):
    manager.save_cases([case])

    with open(manager.file_path, "r") as file:
        cases_data = json.load(file)

    assert len(cases_data) == 1 
    
    #check if the attributes of the saved case match the original case
    assert cases_data[0]["case_id"] == str(case.case_id)
    assert cases_data[0]["report_id"] == str(case.report_id)
    assert cases_data[0]["severity"] == case.severity.value
    assert cases_data[0]["priority"] == case.priority.value
    assert cases_data[0]["status"] == case.status.value

def test_add_case(manager, report):
    cases_before = manager.load_cases()

    new_case = Case(
        report_id=report.report_id,
        severity=CaseSeverity.MAJOR,
        priority=Priority.HIGH
    )

    manager.add_case(new_case)

    cases_after = manager.load_cases()

    assert len(cases_after) == len(cases_before) + 1 
    assert any(item.case_id == new_case.case_id for item in cases_after) #check if the new case is present in the list of cases after saving

def test_add_duplicate_case(manager, case):
    duplicate_case = Case(
        report_id=case.report_id,
        severity=CaseSeverity.MAJOR,
        priority=Priority.HIGH
    )

    with pytest.raises(ValueError, match="An investigation case already exists for this report"):
        manager.add_case(duplicate_case)

def test_create_case(manager, report):
    case = manager.create_case(
        report,
        CaseSeverity.MAJOR,
        Priority.HIGH
    )

    assert isinstance(case, Case)
    assert case.report_id == report.report_id
    assert case.severity == CaseSeverity.MAJOR
    assert case.priority == Priority.HIGH

    saved_cases = manager.load_cases()
    assert any(item.case_id == case.case_id for item in saved_cases) #check if the newly created case is present in the list of saved cases

def test_get_case(manager, case):

    result = manager.get_case(case.case_id)

    assert isinstance(result, Case)
    assert result.case_id == case.case_id

    #check if ValueError is raised for a non-existent case_id
    with pytest.raises(ValueError, match="Investigation case not found"):
        manager.get_case(UUID("00000000-0000-0000-0000-000000000000"))


def test_get_cases_by_status(manager, case):
    cases = manager.get_cases_by_status(CaseStatus.OPEN)

    assert case in cases #check if the test case is in the list of cases with OPEN status
    assert all(item.status == CaseStatus.OPEN for item in cases)

def test_get_case_by_report_id(manager, case):
    result = manager.get_case_by_report_id(case.report_id)

    assert result.report_id == case.report_id

    with pytest.raises(ValueError, match="No investigation case found for the given report"):
        manager.get_case_by_report_id(UUID("00000000-0000-0000-0000-000000000000"))