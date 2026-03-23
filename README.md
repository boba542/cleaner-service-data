# Cleaner Service Lead Research + Outreach Tool

A semi-automated **approval-only** lead workflow for cleaning business website redesign outreach.

## What this project does

1. Loads leads from a source module (mock source included first for safe testing).
2. Scores website quality (no website / weak / basic / decent / strong).
3. Generates a personalized outreach subject + body for each lead.
4. Stores everything in CSV + Excel-friendly XLSX.
5. Opens a local Streamlit review UI where you can:
   - filter leads by city and website status
   - edit subject/body
   - approve or reject leads
   - open website links
6. Sends emails **only** when:
   - lead is approved, and
   - you type `send` in the confirmation input.
7. Logs all sent and skipped records.

## Project structure

```text
.
├── app/
│   ├── config.py
│   ├── data_sources.py
│   ├── drafting.py
│   ├── mailer.py
│   ├── models.py
│   ├── pipeline.py
│   ├── scoring.py
│   └── storage.py
├── data/
├── logs/
├── outputs/
├── config.sample.yaml
├── config.yaml
├── requirements.txt
└── streamlit_app.py
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config.sample.yaml config.yaml
```

Edit `config.yaml` with your SMTP credentials and sending limits.

## Run local review UI

```bash
streamlit run streamlit_app.py
```

Then:
1. Click **Generate mock leads**.
2. Review/edit drafts in the table.
3. Mark `approved_to_send = true` for the rows you want.
4. Type `send` in the approval gate.
5. Click **Send approved now**.

## Dry-run testing (safe)

- Keep `sending.dry_run: true` in `config.yaml`.
- Send flow runs fully but no real emails are sent.
- Sent log still records dry-run actions.

## Replace mock source later

`app/data_sources.py` has a mock loader now. Add new source adapters using only legitimate public listings/business pages and feed rows into `Lead` objects.

## Notes on safety

- No automatic sending on app load.
- Duplicate prevention checks sent log + `sent_status`.
- Rate limiting and delay are configurable.
- Skipped leads are written to `logs/skipped_log.csv`.
