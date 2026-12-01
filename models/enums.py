from enum import Enum

class EventType(str, Enum):    
    MEDICATION = "medication"    
    FALL = "fall"    
    PROCEDURE = "procedure"    
    EQUIPMENT = "equipment"    
    OTHER = "other"

class SeverityEstimate(str, Enum):    
    NO_HARM = "no_harm"    
    MINOR = "minor"    
    MAJOR = "major"    
    DEATH = "death"

class CaseSeverity(str, Enum):    
    NONE = "none"    
    MINOR = "minor"    
    MAJOR = "major"    
    DEATH = "death"

class Priority(str, Enum):    
    STANDARD = "standard"    
    HIGH = "high"

class CaseStatus(str, Enum):    
    OPEN = "open"    
    INVESTIGATING = "investigating"    
    ACTIONS_OPEN = "actions_open"    
    VERIFYING = "verifying"    
    CLOSED = "closed"

class ActionStatus(str, Enum):    
    OPEN = "open"    
    COMPLETE = "complete"    
    VERIFIED = "verified"

class ActionType(str, Enum):    
    SYSTEM_CHANGE = "system_change"    
    TRAINING = "training"    
    OTHER = "other"

class AlertStatus(str, Enum):    
    NEW = "new"    
    REVIEWED = "reviewed"    
    LINKED = "linked"

class Channel(str, Enum):    
    EMAIL = "email"    
    SMS = "sms"

class EscalationLevel(str, Enum):    
    UNIT_MANAGER = "unit_manager"    
    QUALITY_COMMITTEE = "quality_committee"