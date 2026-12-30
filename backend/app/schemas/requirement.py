from .analysis import Status, Text
from .project import Version


class Edit(Version):
    requirement_text: Text
    user_status_override: Status | None
    checked: bool = False
