from __future__ import annotations

import logging
import smtplib
import time
from datetime import datetime, timedelta
from email.message import EmailMessage

from app.models import Lead
from app.storage import SENT_LOG_CSV, SKIPPED_LOG_CSV, append_log, load_sent_emails

logger = logging.getLogger(__name__)


def _to_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def send_approved_leads(leads: list[Lead], config: dict) -> tuple[int, int]:
    send_cfg = config["sending"]
    email_cfg = config["email"]
    dry_run = _to_bool(send_cfg.get("dry_run", True))
    delay_seconds = int(send_cfg.get("delay_seconds", 2))
    rate_limit_per_minute = int(send_cfg.get("rate_limit_per_minute", 20))

    sent_cache = load_sent_emails()
    sent_count = 0
    skipped_count = 0
    sent_in_window = 0
    window_started = time.time()

    smtp_server = email_cfg.get("smtp_server", "")
    smtp_port = int(email_cfg.get("smtp_port", 587))
    smtp_user = email_cfg.get("smtp_user", "")
    smtp_password = email_cfg.get("smtp_password", "")
    sender_email = email_cfg.get("sender_email", "")

    smtp_conn = None
    if not dry_run:
        smtp_conn = smtplib.SMTP(smtp_server, smtp_port, timeout=15)
        smtp_conn.starttls()
        smtp_conn.login(smtp_user, smtp_password)

    try:
        for lead in leads:
            if lead.rejected or not lead.approved_to_send:
                skipped_count += 1
                append_log(
                    SKIPPED_LOG_CSV,
                    {
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "business_name": lead.business_name,
                        "email": lead.email,
                        "reason": "Not approved or rejected",
                    },
                )
                continue

            if (lead.business_name, lead.email) in sent_cache or lead.sent_status == "sent":
                skipped_count += 1
                append_log(
                    SKIPPED_LOG_CSV,
                    {
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "business_name": lead.business_name,
                        "email": lead.email,
                        "reason": "Duplicate prevention",
                    },
                )
                continue

            if not lead.email:
                skipped_count += 1
                append_log(
                    SKIPPED_LOG_CSV,
                    {
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "business_name": lead.business_name,
                        "email": lead.email,
                        "reason": "Missing email",
                    },
                )
                continue

            elapsed = time.time() - window_started
            if sent_in_window >= rate_limit_per_minute and elapsed < 60:
                time.sleep(60 - elapsed)
                window_started = time.time()
                sent_in_window = 0

            if dry_run:
                logger.info("DRY-RUN: would send email to %s <%s>", lead.business_name, lead.email)
            else:
                msg = EmailMessage()
                msg["Subject"] = lead.outreach_email_subject
                msg["From"] = sender_email
                msg["To"] = lead.email
                msg.set_content(lead.outreach_email_body)
                smtp_conn.send_message(msg)

            lead.mark_sent()
            lead.follow_up_due = (datetime.utcnow() + timedelta(days=3)).date().isoformat()
            sent_count += 1
            sent_in_window += 1
            sent_cache.add((lead.business_name, lead.email))
            append_log(
                SENT_LOG_CSV,
                {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "business_name": lead.business_name,
                    "email": lead.email,
                    "subject": lead.outreach_email_subject,
                    "dry_run": dry_run,
                },
            )
            time.sleep(delay_seconds)
    finally:
        if smtp_conn is not None:
            smtp_conn.quit()

    return sent_count, skipped_count
