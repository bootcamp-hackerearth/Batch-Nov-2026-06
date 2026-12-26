# Adverse Event Reporting API (HC-CP-06)

A REST API for reporting, triaging and investigating patient-safety incidents.

- Serious events (major harm or death) notify the safety lead by email and SMS.
- A case closes only when every action is verified and a closing note exists.
- Three or more events of the same type in one unit within 30 days raise a pattern alert.
- Dashboards and regulator exports never expose reporter or patient identity.

**Stack:** Python · Flask · Flask-SQLAlchemy · Flask-Migrate · Flask-CORS · MySQL · pytest

---

## 1. Quick start

**Requirements:** Python 3.10 or newer, MySQL 8.0.16 or newer (needed for `CHECK` constraints).

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-06
cd safety-reporting
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
```

Edit `.env` with your MySQL user and password (section 2), then create the database:

```sql
CREATE DATABASE safety CHARACTER SET utf8mb4;
```

Create the tables and start the server:

```bash
flask --app api db upgrade
flask --app api run --debug
```

Check it works: open `http://127.0.0.1:5000/api/v1/health`. It should return `{"status": "ok"}`.

## 2. Configuration

Settings are read from `.env`. Never commit `.env`; `.env.example` holds placeholder values.

| Variable | Example | Purpose |
|---|---|---|
| `DATABASE_URL` | `mysql+pymysql://user:password@localhost:3306/safety` | Main database |
| `SECRET_KEY` | any long random text | Flask secret key |
| `SERIOUS_ESCALATION_SECONDS` | `60` | R-01 |
| `ACTION_ESCALATE_UNIT_DAYS` | `7` | R-02 |
| `ACTION_ESCALATE_COMMITTEE_DAYS` | `21` | R-02 |
| `PATTERN_COUNT` | `3` | R-04 |
| `PATTERN_WINDOW_DAYS` | `30` | R-04 |
| `NARRATIVE_MAX_CHARS` | `1000` | R-06 |

The rule values have defaults, so only `DATABASE_URL` and `SECRET_KEY` are required.

## 3. Project structure

```
safety-reporting/
├── api/                    Flask application
│   ├── __init__.py         create_app() (application factory)
│   ├── config.py           Development / Testing / Production config
│   ├── extensions.py       db, migrate, cors
│   ├── errors.py           exception -> JSON error handlers
│   ├── time_utils.py       UTC conversion helpers
│   ├── blueprints/         routes (reports, cases, actions, patterns, export)
│   ├── Services/           glue between routes and the business rules
│   ├── repositories/       database reads and writes
│   ├── mappers/            database row <-> business object
│   └── orm_models/         SQLAlchemy table definitions
├── models/                 business objects and enums (dataclasses)
├── intake/                 report validation (R-06)
├── triage/                 severity and priority rules (R-01)
├── cases/                  case workflow and closing rules (R-03)
├── patterns/               pattern detection (R-04)
├── reports/                dashboard counts and regulatory export (R-05)
├── jobs/                   overdue escalation (R-02), effectiveness check (R-07)
├── migrations/             Flask-Migrate revisions
├── sql/                    ddl.sql, queries.sql, transaction_demo.sql
├── postman/                Postman collection and environment
├── data/                   sample data and patient name list
├── tests/                  pytest tests
└── config.py, exceptions.py, requirements.txt, .env.example
```

**How a request flows:** route, then service, then the business rule classes, then a repository, then MySQL. Only repositories touch the database, and only routes touch HTTP.

## 4. API conventions

| Item | Rule |
|---|---|
| Base URL | `http://127.0.0.1:5000/api/v1` |
| Format | JSON requests and responses. The export returns CSV. |
| Times | UTC, ISO 8601, for example `2026-12-10T09:30:00Z`. A time without a timezone is rejected. |
| Dates | `YYYY-MM-DD` |
| IDs | UUID strings |
| Caller identity | `POST /actions/{id}/complete` reads the caller from the header `X-User-Id` (temporary, until login exists). |
| CORS | Enabled |

**Every error uses the same shape:**
```json
{
  "error": "invalid_report",
  "message": "Narrative must be 1000 characters or fewer."
}
```

## 5. Endpoints

| # | Method and path | Purpose | Success |
|---|---|---|---|
| 1 | `POST /reports` | Submit a report | 201 |
| 2 | `GET /cases` | Case worklist with filters | 200 |
| 3 | `POST /cases/{case_id}/investigation` | Save the root cause | 200 |
| 4 | `POST /cases/{case_id}/actions` | Add a corrective action | 201 |
| 5 | `POST /actions/{action_id}/complete` | The owner marks an action complete | 200 |
| 6 | `POST /actions/{action_id}/verify` | Another person verifies an action | 200 |
| 7 | `POST /cases/{case_id}/close` | Close a case | 200 |
| 8 | `GET /patterns` | List pattern alerts | 200 |
| 9 | `GET /export/regulatory` | Anonymised CSV for regulators | 200 |

### 5.1 `POST /reports`

Submit an adverse event report. The API validates it, triages it, opens a case, creates notifications for serious events, and checks for patterns, all in one transaction.

**Request**
```json
{
  "event_at": "2026-12-10T09:30:00Z",
  "unit_id": "unit-4",
  "event_type": "medication",
  "severity_estimate": "death",
  "narrative": "Wrong insulin dose given to patient in bed 12.",
  "reporter_ref": "N123",
  "high_alert_medicine_tag": true
}
```

| Field | Required | Values |
|---|---|---|
| `event_at` | yes | ISO 8601 with timezone |
| `unit_id` | yes | text |
| `event_type` | yes | `medication`, `fall`, `procedure`, `equipment`, `other` |
| `severity_estimate` | yes | `no_harm`, `minor`, `major`, `death` |
| `narrative` | yes | up to 1000 characters, no patient names |
| `reporter_ref` | no | leave it out for an anonymous report |
| `high_alert_medicine_tag` | no | `true` or `false` (default `false`) |

**Response `201`**
```json
{
  "report_id": "0b0d8d3e-7c4a-4a52-9f0e-2c1d5a7e9b11",
  "case_id": "6f1e3b9a-2d44-4c6b-8a0f-5e7c9d1a3b22",
  "priority": "high"
}
```

**Errors:** `400` body is not a JSON object · `422` narrative over 1000 characters, patient name in the narrative, missing or invalid field.
**Rules:** R-01, R-04, R-06.

### 5.2 `GET /cases`

Case worklist. Oldest cases first.

**Query parameters (both optional):** `status` (`open`, `investigating`, `actions_open`, `verifying`, `closed`) and `priority` (`standard`, `high`).

Example: `GET /api/v1/cases?status=open&priority=high`

**Response `200`**
```json
[
  {
    "case_id": "6f1e3b9a-2d44-4c6b-8a0f-5e7c9d1a3b22",
    "severity": "death",
    "status": "open",
    "age_days": 2
  }
]
```
`age_days` counts from the day the case opened (to the closing day for closed cases).

**Errors:** `422` invalid `status` or `priority` value.

### 5.3 `POST /cases/{case_id}/investigation`

Save the root cause. An `open` case becomes `investigating`.

**Request**
```json
{
  "root_cause": {
    "people": "Night shift understaffed",
    "process": "No separate storage for look-alike vials",
    "equipment": "Labels look nearly identical",
    "environment": "Dim medication room"
  }
}
```
Allowed keys are `people`, `process`, `equipment`, `environment`. Values are text or `null`, and at least one must have text.

**Response `200`**
```json
{ "status": "investigating" }
```

**Errors:** `400` not a JSON object · `404` case not found · `409` case is closed · `422` invalid `root_cause`.

### 5.4 `POST /cases/{case_id}/actions`

Add a corrective or preventive action. The case becomes `actions_open`.

**Request**
```json
{
  "description": "Relabel insulin vials",
  "owner": "nurse-1",
  "due_date": "2026-12-17",
  "type": "system_change"
}
```
`type` is `system_change`, `training` or `other` (default `other`). A due date of today is allowed. A past date is not.

**Response `201`**
```json
{ "action_id": "a3c2f0de-1b6a-4e1d-93aa-7d2f4c6b8e01" }
```

**Errors:** `400` not a JSON object · `404` case not found · `409` case is closed · `422` past due date or invalid field.

### 5.5 `POST /actions/{action_id}/complete`

The action owner marks it done. When every action in the case is complete, the case moves to `verifying`.

**Headers:** `X-User-Id: nurse-1` (must equal the action's owner)

**Request**
```json
{ "evidence_note": "Vials relabelled and shelves separated" }
```

**Response `200`**
```json
{ "status": "complete" }
```

**Errors:** `400` missing `X-User-Id` or body is not JSON · `403` caller is not the owner · `404` action not found · `409` action is not open · `422` blank `evidence_note`.

### 5.6 `POST /actions/{action_id}/verify`

A different person confirms the action was done.

**Request**
```json
{ "verifier_id": "safety-1" }
```

**Response `200`**
```json
{ "status": "verified" }
```

**Errors:** `400` not a JSON object · `403` verifier is the owner · `404` action not found · `409` already verified · `422` action not complete yet, or blank `verifier_id`.

### 5.7 `POST /cases/{case_id}/close`

Close a case. It must be `verifying`, have at least one action, every action must be verified, and a closing note must be given.

**Request**
```json
{ "closing_note": "Fix confirmed on the ward" }
```

**Response `200`**
```json
{ "status": "closed" }
```

**Errors:** `400` not a JSON object · `404` case not found · `409` case already closed · `422` any rule above is not met. A failed close changes nothing.
**Rule:** R-03.

### 5.8 `GET /patterns`

List pattern alerts, newest window first.

**Query parameter (optional):** `status` (`new`, `reviewed`, `linked`).

**Response `200`**
```json
[
  {
    "alert_id": "d90a1c7e-4b2f-4a0c-8f61-3e5b7a9c0d44",
    "unit_id": "unit-4",
    "event_type": "fall",
    "count": 3
  }
]
```

**Errors:** `422` invalid `status`.
**Rule:** R-04.

### 5.9 `GET /export/regulatory`

CSV of events in a date range, with **no reporter or patient identifiers**.

**Query parameters (both required):** `from` and `to`, as `YYYY-MM-DD`. Both dates are included.

Example: `GET /api/v1/export/regulatory?from=2026-12-01&to=2026-12-31`

**Response `200`** (`Content-Type: text/csv`, downloaded as `regulatory_export_<from>_<to>.csv`)
```csv
event_date,unit,type,severity,case_status
2026-12-10,unit-4,medication,death,open
2026-12-11,unit-2,fall,minor,closed
```
Severity and status come from the triaged case. A report with no case shows `unknown`.

**Errors:** `422` missing parameter, wrong date format, or `from` after `to`.
**Rule:** R-05.

## 6. Status codes

| Code | Meaning |
|---|---|
| 200 / 201 | Success / created |
| 400 | Body is not valid JSON, or a required header is missing |
| 403 | Caller is not allowed (not the owner, or the verifier is the owner) |
| 404 | Case or action not found |
| 409 | Wrong state (case closed, action already complete or verified) |
| 422 | Valid JSON that breaks a business rule |
| 500 | Unexpected error. Details are logged and never returned. |
