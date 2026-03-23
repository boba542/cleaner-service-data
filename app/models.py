from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime


def to_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


@dataclass
class Lead:
    business_name: str
    city: str
    country: str
    website_url: str = ""
    email: str = ""
    phone: str = ""
    google_maps_url: str = ""
    instagram_url: str = ""
    website_status: str = "basic"
    website_notes: str = ""
    personalization_reason: str = ""
    outreach_email_subject: str = ""
    outreach_email_body: str = ""
    approved_to_send: bool = False
    sent_status: str = "pending"
    sent_at: str = ""
    follow_up_due: str = ""
    source: str = "mock"
    priority_score: int = 0
    rejected: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Lead":
        normalized = {
            **data,
            "approved_to_send": to_bool(data.get("approved_to_send", False)),
            "rejected": to_bool(data.get("rejected", False)),
            "priority_score": int(data.get("priority_score", 0) or 0),
        }
        return cls(**normalized)

    def mark_sent(self) -> None:
        self.sent_status = "sent"
        self.sent_at = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
