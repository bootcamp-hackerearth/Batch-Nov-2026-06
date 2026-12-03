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