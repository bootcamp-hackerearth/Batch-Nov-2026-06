import config
from intake.exceptions import ValidationError

class ReportValidator:

   # R-06: the name list comes from the safety team, so it is passed in here
    def __init__(self, name_list):
        self.name_list=name_list

    def check_narrative(self, text):

        if not text or not text.strip():
            raise ValidationError("Description cannot be empty.")

        if len(text) > config.NARRATIVE_MAX_CHARS:
            raise ValidationError(
                f"Description should contains only {config.NARRATIVE_MAX_CHARS} characters."
            )

        for name in self.name_list:
            if name.lower() in text.lower():
                raise ValidationError("Description should not contain patient names.")

        return text