from __future__ import annotations

import logging

from app.config import load_config
from app.mailer import send_approved_leads
from app.pipeline import run_mock_pipeline
from app.storage import save_leads

logging.basicConfig(level=logging.INFO)


def main() -> None:
    config = load_config()
    leads = run_mock_pipeline(
        sender_name=config["email"]["sender_name"],
        offer_text=config["drafting"]["offer_text"],
    )
    for lead in leads:
        if lead.priority_score >= 7 and lead.email:
            lead.approved_to_send = True
    save_leads(leads)
    sent, skipped = send_approved_leads(leads, config)
    save_leads(leads)
    print(f"Dry-run complete. Sent={sent}, Skipped={skipped}")


if __name__ == "__main__":
    main()
