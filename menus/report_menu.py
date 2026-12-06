# ==========================================
# 1. SUBMIT ADVERSE EVENT REPORT
# ==========================================
def submit_report_menu(services):
    report_form = services["report_form"]
    report = report_form.run()
    print("\n")

    triage_rules = services["triage_rules"]
    case_severity, priority = triage_rules.determine_triage(report)
    print(f"Triage Result: Case Severity - {case_severity.name}, Priority - {priority.name}")
    print("\n")

    pattern_detection_service = services["pattern_detection_service"]
    pattern_detection_service.detect_patterns()

    try:
        case_manager = services["case_manager"]
        new_case = case_manager.create_case(report, case_severity, priority)
        print(f"New case created with ID: {new_case.case_id}")
        print("\n")
        triage_rules.escalate_case(new_case)
    except Exception as e:
        print(f"Error creating case: {e}")