DROP TABLE IF EXISTS `case`;
DROP TABLE IF EXISTS event_report;


CREATE TABLE event_report (
    report_id CHAR(36) PRIMARY KEY,
    event_at DATETIME NOT NULL,
    unit_id VARCHAR(50) NOT NULL,

    event_type VARCHAR(20) NOT NULL,
    severity_estimate VARCHAR(20) NOT NULL,

    narrative VARCHAR(1000) NOT NULL,

    submitted_at DATETIME NOT NULL,

    high_alert_medicine_tag BOOLEAN NOT NULL DEFAULT FALSE,

    CONSTRAINT chk_event_type
        CHECK (event_type IN (
            'medication',
            'fall',
            'procedure',
            'equipment',
            'other'
        )),

    CONSTRAINT chk_severity_estimate
        CHECK (severity_estimate IN (
            'no_harm',
            'minor',
            'major',
            'death'
        )),

    CONSTRAINT chk_narrative_length
        CHECK (CHAR_LENGTH(narrative) <= 1000)
);




CREATE TABLE `case` (
    case_id CHAR(36) PRIMARY KEY,

    report_id CHAR(36) NOT NULL UNIQUE,

    severity VARCHAR(10) NOT NULL,
    priority VARCHAR(10) NOT NULL,

    status VARCHAR(20) NOT NULL DEFAULT 'open',

    root_cause JSON,

    opened_at DATETIME NOT NULL,
    closed_at DATETIME,

    closing_note TEXT,

    CONSTRAINT fk_case_event_report
        FOREIGN KEY (report_id)
        REFERENCES event_report(report_id),

    CONSTRAINT chk_case_severity
        CHECK (severity IN (
            'none',
            'minor',
            'major',
            'death'
        )),

    CONSTRAINT chk_case_priority
        CHECK (priority IN (
            'standard',
            'high'
        )),

    CONSTRAINT chk_case_status
        CHECK (status IN (
            'open',
            'investigating',
            'actions_open',
            'verifying',
            'closed'
        ))
);
