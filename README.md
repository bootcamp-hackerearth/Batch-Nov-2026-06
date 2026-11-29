# Batch-Nov-2026-06

HC-CP-06 – Adverse Event Reporting and Investigation System

1. Problem Statement

Healthcare facilities often rely on paper-based or verbal methods to report adverse events, resulting in delayed, inconsistent, and incomplete reporting. The lack of centralized investigation and action tracking makes it difficult to identify root causes and recurring incidents.

This project aims to develop a centralized system to improve adverse event reporting, investigation, follow-up, and patient safety.

2. Key Features

* Reporting Form(F-01): Submit adverse event reports with anonymous reporting support.
* Triage Rules(F-02): Classify and prioritize events based on severity.
* Investigation Case (F-03): Create cases, document root causes, and manage investigations.
* Action Tracking (F-04): Assign, monitor, and escalate corrective actions.
* Closure rules (F-05): Verify actions before closing cases.
* Pattern Detection (F-06): Identify recurring adverse events.
* Anonymised Dashboard and Export (F-07): Display anonymized statistics and generate regulatory reports.

3. Repository Structure

Batch-Nov-2026-06/
│
├── intake/          # Reporting form and validation
├── triage/          # Triage rules
├── cases/           # Investigation cases and actions
├── patterns/        # Pattern detection
├── reports/         # Dashboard and data export
├── jobs/            # Escalations and effectiveness checks
├── api/             # API endpoints
├── tests/           # Test cases
├── data/            # Synthetic sample data
├── README.md

4. Setup

Prerequisites

* Python 3.10+
* Git

Installation

# Clone the repository
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-06.git
# Navigate to the project
cd Batch-Nov-2026-06
# Create a virtual environment
python -m venv .venv
# Activate the environment (Windows PowerShell)
.venv\Scripts\Activate.ps1
# Install dependencies (after requirements.txt is created)
pip install -r requirements.txt
