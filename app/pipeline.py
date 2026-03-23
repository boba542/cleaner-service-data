from __future__ import annotations

import logging

from app.data_sources import load_mock_leads
from app.drafting import generate_body, generate_subject
from app.models import Lead
from app.scoring import WebsiteSignals, score_website

logger = logging.getLogger(__name__)


def infer_mock_signals(lead: Lead) -> WebsiteSignals:
    if not lead.website_url:
        return WebsiteSignals(has_website=False)

    url = lead.website_url.lower()
    return WebsiteSignals(
        has_website=True,
        broken_website=url.startswith("http://"),
        no_clear_cta="example" in url,
        outdated_layout="example" in url,
        poor_mobile="office" in url,
        missing_trust_elements="example" in url,
        weak_service_structure="example" in url,
        poor_contact_flow="example" in url,
        very_slow_or_empty=False,
        generic_template="example" in url,
        no_ssl_or_branding=url.startswith("http://"),
    )


def enrich_lead(lead: Lead, sender_name: str, offer_text: str) -> Lead:
    signals = infer_mock_signals(lead)
    score, status, notes = score_website(signals)
    lead.priority_score = score
    lead.website_status = status
    lead.website_notes = notes
    lead.personalization_reason = _personalization_reason(lead)
    lead.outreach_email_subject = generate_subject(lead)
    lead.outreach_email_body = generate_body(lead, sender_name=sender_name, offer_text=offer_text)
    lead.sent_status = lead.sent_status or "pending"
    return lead


def _personalization_reason(lead: Lead) -> str:
    if lead.website_status == "no website":
        return "I could not find a website, which means you're likely missing inquiries from people searching online"
    if lead.website_status in {"weak", "basic"}:
        return "your website looks like it could be updated to improve trust and conversion"
    return "you have good local visibility already"


def run_mock_pipeline(sender_name: str, offer_text: str) -> list[Lead]:
    leads = load_mock_leads()
    enriched = [enrich_lead(lead, sender_name=sender_name, offer_text=offer_text) for lead in leads]
    logger.info("Processed %s leads from mock source", len(enriched))
    return enriched
