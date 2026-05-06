from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class EmailMessage:
    uid: str
    sender: str
    subject: str
    body: str
    received_at: datetime = field(default_factory=datetime.now)
    is_processed: bool = False

@dataclass
class AIResponse:
    draft: str
    confidence: float
    suggested_subject: str = ""
    notes: str = ""