from __future__ import annotations

from app.models import Lead


SUBJECT_TEMPLATES = [
    "A free website idea for {business_name}",
    "Quick website idea for {business_name}",
    "Website improvement idea for {business_name}",
]


def generate_subject(lead: Lead) -> str:
    idx = (sum(ord(c) for c in lead.business_name) + len(lead.city)) % len(SUBJECT_TEMPLATES)
    return SUBJECT_TEMPLATES[idx].format(business_name=lead.business_name)


def generate_body(lead: Lead, sender_name: str, offer_text: str) -> str:
    reason = lead.personalization_reason or "you already have some local visibility"
    city = lead.city
    return (
        f"Hi {lead.business_name},\n\n"
        f"I was reviewing cleaning businesses in {city} and came across yours. "
        f"From what I saw, {reason}, and I think a sharper website could help you look even more professional and win more inquiries.\n\n"
        "I build simple, modern websites for cleaning companies and can share a quick sample idea for your business. "
        f"{offer_text}\n\n"
        "Would you like me to send it over?\n\n"
        f"Best,\n{sender_name}"
    )
