from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from app.models import Lead


LEADS_CSV = Path("outputs/leads.csv")
LEADS_XLSX = Path("outputs/leads.xlsx")
SENT_LOG_CSV = Path("logs/sent_log.csv")
SKIPPED_LOG_CSV = Path("logs/skipped_log.csv")


def ensure_dirs() -> None:
    LEADS_CSV.parent.mkdir(parents=True, exist_ok=True)
    SENT_LOG_CSV.parent.mkdir(parents=True, exist_ok=True)


def save_leads(leads: Iterable[Lead]) -> None:
    ensure_dirs()
    df = pd.DataFrame([lead.to_dict() for lead in leads])
    df.to_csv(LEADS_CSV, index=False)
    df.to_excel(LEADS_XLSX, index=False)


def load_leads() -> list[Lead]:
    if not LEADS_CSV.exists():
        return []
    df = pd.read_csv(LEADS_CSV).fillna("")
    records = df.to_dict(orient="records")
    return [Lead.from_dict(record) for record in records]


def append_log(path: Path, row: dict) -> None:
    ensure_dirs()
    df = pd.DataFrame([row])
    if path.exists():
        df.to_csv(path, mode="a", header=False, index=False)
    else:
        df.to_csv(path, index=False)


def load_sent_emails() -> set[tuple[str, str]]:
    if not SENT_LOG_CSV.exists():
        return set()
    df = pd.read_csv(SENT_LOG_CSV).fillna("")
    return set(zip(df["business_name"], df["email"]))
