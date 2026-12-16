DROP TABLE IF EXISTS `action`;
DROP TABLE IF EXISTS pattern_alert;
DROP TABLE IF EXISTS `case`;
DROP TABLE IF EXISTS reporter_identity;
DROP TABLE IF EXISTS event_report;
DROP TABLE IF EXISTS notification;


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



CREATE TABLE `action` (
    action_id CHAR(36) PRIMARY KEY,
    case_id CHAR(36) NOT NULL,
    description TEXT NOT NULL,
    owner VARCHAR(100) NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    verified_by VARCHAR(100),
    action_type VARCHAR(20) NOT NULL,
    evidence_note TEXT,

    CONSTRAINT fk_action_case
        FOREIGN KEY (case_id) REFERENCES `case`(case_id),

    CONSTRAINT chk_action_status
        CHECK (status IN ('open', 'complete', 'verified')),

    CONSTRAINT chk_action_type
        CHECK (action_type IN ('system_change', 'training', 'other'))
);



CREATE TABLE pattern_alert (
    alert_id CHAR(36) PRIMARY KEY,
    unit_id VARCHAR(50) NOT NULL,
    event_type VARCHAR(20) NOT NULL,
    window_start DATE NOT NULL,
    window_end DATE NOT NULL,
    report_ids JSON NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',

    CONSTRAINT chk_pattern_alert_event_type
        CHECK (event_type IN ('medication', 'fall', 'procedure', 'equipment', 'other')),

    CONSTRAINT chk_pattern_alert_status
        CHECK (status IN ('new', 'reviewed', 'linked')),

    CONSTRAINT chk_pattern_alert_window
        CHECK (window_start <= window_end)
);




CREATE TABLE notification (
    id CHAR(36) PRIMARY KEY,
    case_id CHAR(36) NOT NULL,
    recipient_role VARCHAR(30) NOT NULL,
    channel VARCHAR(10) NOT NULL,
    sent_at DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'sent',

    CONSTRAINT fk_notification_case
        FOREIGN KEY (case_id) REFERENCES `case`(case_id),

    CONSTRAINT chk_notification_role
        CHECK (recipient_role IN (
            'safety_lead',
            'safety_officer',
            'unit_manager',
            'quality_committee'
        )),

    CONSTRAINT chk_notification_channel
        CHECK (channel IN ('email', 'sms'))
);



CREATE TABLE reporter_identity (
    report_id CHAR(36) PRIMARY KEY,

    reporter_ref VARCHAR(100) NOT NULL,

    CONSTRAINT fk_reporter_identity_event_report
        FOREIGN KEY (report_id)
        REFERENCES event_report(report_id)
);
