import json
from dataclasses import asdict

import config
from models.reporter_identity import ReporterIdentity


class ReportSubmission:

    def __init__(self, validator):
        self.validator = validator

    def save_to_file(self, filename, item):
        #reading what is already saved in the file
        try:
            with open(filename, "r") as file:
                content = file.read()

            #checking whether the file has data
            if content:
                data = json.loads(content) 
            else:
                data = [] 

        except FileNotFoundError:
            data = []   # the file is not there we need to start with an empty list

        # turn the report into a dictionary and add it to the list
        item_data = asdict(item)
        data.append(item_data)

        # write the full list back into the file
        with open(filename, "w") as file:
            json.dump(data, file, indent=2, default=str)

    def submit(self, report, reporter_ref=None):
        # check the description (R-06); a wrong one stops here
        self.validator.check_narrative(report.narrative)

        # save the report in the reports file
        self.save_to_file(config.REPORTS_FILE, report)

        # save the reporter ID in a separate file, only if one was given (T-02)
        if reporter_ref is not None:
            identity = ReporterIdentity(report.report_id, reporter_ref)
            self.save_to_file(config.IDENTITIES_FILE, identity)


    def read_reports(self):
        # read the saved list from the reports file
        try:
            with open(config.REPORTS_FILE, "r") as file:
                content = file.read()

            if content:
                return json.loads(content)
            return []

        except FileNotFoundError:
            return []   # no file yet, so there are no reports

    def print_report(self, report):
        # print one report in a readable way
        print("Report ID  :", report["report_id"])
        print("Event time :", report["event_at"])
        print("Unit       :", report["unit_id"])
        print("Event type :", report["event_type"])
        print("Severity   :", report["severity_estimate"])
        print("High alert :", report["high_alert_medicine_tag"])
        print("Description:", report["narrative"])
        print("Submitted  :", report["submitted_at"])
        print("-" * 40)

    def show_all(self):
        # display every saved report
        reports = self.read_reports()

        if not reports:
            print("No reports saved yet.")
            return

        for report in reports:
            self.print_report(report)

    def show_one(self, report_id):
        # display only the report whose ID matches
        reports = self.read_reports()

        for report in reports:
            if report["report_id"] == report_id.strip():
                self.print_report(report)
                return

        print("No report found with ID:", report_id)