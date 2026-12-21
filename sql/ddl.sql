
-- =====================================================
-- ADVERSE EVENT REPORTING SYSTEM
-- Sprint 2 - MySQL 8.0
-- =====================================================

CREATE DATABASE IF NOT EXISTS safety_reporting;
USE safety_reporting;

-- 1. EVENT REPORT
CREATE TABLE event_report (
    report_id CHAR(36) PRIMARY KEY,
    event_at DATETIME NOT NULL,
    unit_id VARCHAR(100) NOT NULL,
    event_type VARCHAR(30) NOT NULL,
    severity_estimate VARCHAR(30) NOT NULL,
    narrative VARCHAR(1000) NOT NULL,
    submitted_at DATETIME NOT NULL,
    high_alert_medicine_tag BOOLEAN NOT NULL DEFAULT FALSE,

    CONSTRAINT chk_event_type CHECK (
        event_type IN ('medication', 'fall', 'procedure', 'equipment', 'other')
    ),

    CONSTRAINT chk_severity_estimate CHECK (
        severity_estimate IN ('no_harm', 'minor', 'major', 'death')
    ),

    CONSTRAINT chk_narrative_length CHECK (
        CHAR_LENGTH(narrative) <= 1000
    )
);

-- 2. REPORTER IDENTITY
CREATE TABLE reporter_identity (
    report_id CHAR(36) PRIMARY KEY,
    reporter_ref VARCHAR(100) NOT NULL,

    CONSTRAINT fk_identity_report
        FOREIGN KEY (report_id)
        REFERENCES event_report(report_id)
);

-- 3. CASE
CREATE TABLE `case` (
    case_id CHAR(36) PRIMARY KEY,
    report_id CHAR(36) NOT NULL UNIQUE,
    severity VARCHAR(30) NOT NULL,
    priority VARCHAR(20) NOT NULL,
    status VARCHAR(30) NOT NULL,
    root_cause JSON NOT NULL,
    opened_at DATETIME NOT NULL,
    closed_at DATETIME NULL,
    closing_note TEXT NULL,

    CONSTRAINT fk_case_report
        FOREIGN KEY (report_id)
        REFERENCES event_report(report_id),

    CONSTRAINT chk_case_severity CHECK (
        severity IN ('none', 'minor', 'major', 'death')
    ),

    CONSTRAINT chk_case_priority CHECK (
        priority IN ('standard', 'high')
    ),

    CONSTRAINT chk_case_status CHECK (
        status IN (
            'open', 'investigating', 'actions_open',
            'verifying', 'closed'
        )
    )
);

-- 4. ACTION
CREATE TABLE action (
    action_id CHAR(36) PRIMARY KEY,
    case_id CHAR(36) NOT NULL,
    description VARCHAR(500) NOT NULL,
    owner VARCHAR(100) NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open',
    action_type VARCHAR(30) NOT NULL DEFAULT 'other',
    evidence_note TEXT NULL,
    verified_by VARCHAR(100) NULL,

    CONSTRAINT fk_action_case
        FOREIGN KEY (case_id)
        REFERENCES `case`(case_id),

    CONSTRAINT chk_action_status CHECK (
        status IN ('open', 'complete', 'verified')
    ),

    CONSTRAINT chk_action_type CHECK (
        action_type IN ('system_change', 'training', 'other')
    ),

    INDEX idx_action_case (case_id),
    INDEX idx_action_due_date (due_date)
);

-- 5. NOTIFICATION
CREATE TABLE notification (
    notification_id CHAR(36) PRIMARY KEY,
    case_id CHAR(36) NOT NULL,
    recipient_role VARCHAR(100) NOT NULL,
    channel VARCHAR(20) NOT NULL,
    status VARCHAR(30) NOT NULL,
    sent_at DATETIME NULL,

    CONSTRAINT fk_notification_case
        FOREIGN KEY (case_id)
        REFERENCES `case`(case_id),

    CONSTRAINT chk_notification_channel CHECK (
        channel IN ('email', 'sms')
    ),

    INDEX idx_notification_case (case_id)
);

-- 6. PATTERN ALERT
CREATE TABLE pattern_alert (
    alert_id CHAR(36) PRIMARY KEY,
    unit_id VARCHAR(100) NOT NULL,
    event_type VARCHAR(30) NOT NULL,
    window_start DATE NOT NULL,
    window_end DATE NOT NULL,
    report_ids JSON NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',

    CONSTRAINT chk_alert_status CHECK (
        status IN ('new', 'reviewed', 'linked')
    ),

    CONSTRAINT chk_pattern_window CHECK (
        window_start <= window_end
    )
);

-- Verify tables
SHOW TABLES;
