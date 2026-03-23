from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
import streamlit as st

from app.config import load_config
from app.mailer import send_approved_leads
from app.models import Lead
from app.pipeline import run_mock_pipeline
from app.storage import LEADS_CSV, SENT_LOG_CSV, load_leads, save_leads

logging.basicConfig(level=logging.INFO)

st.set_page_config(page_title="Lead Research + Outreach", layout="wide")
st.title("Cleaning Business Lead Research + Outreach")
st.caption("Approval-only workflow: nothing sends until you approve leads and type 'send'.")

config = load_config()
sender_name = config["email"]["sender_name"]
offer_text = config["drafting"]["offer_text"]

left, right = st.columns([1, 1])
with left:
    if st.button("Generate mock leads"):
        leads = run_mock_pipeline(sender_name=sender_name, offer_text=offer_text)
        save_leads(leads)
        st.success(f"Generated and saved {len(leads)} mock leads.")

with right:
    st.write(f"Leads CSV: `{LEADS_CSV}`")

if not LEADS_CSV.exists():
    st.info("No leads yet. Click 'Generate mock leads' first.")
    st.stop()

leads = load_leads()
df = pd.DataFrame([lead.to_dict() for lead in leads])

st.subheader("Filters")
filter_col1, filter_col2 = st.columns(2)
with filter_col1:
    city_options = ["All"] + sorted(df["city"].dropna().unique().tolist())
    selected_city = st.selectbox("City", city_options)
with filter_col2:
    status_options = ["All"] + sorted(df["website_status"].dropna().unique().tolist())
    selected_status = st.selectbox("Website status", status_options)

filtered_df = df.copy()
if selected_city != "All":
    filtered_df = filtered_df[filtered_df["city"] == selected_city]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["website_status"] == selected_status]

st.subheader("Review and edit outreach")
editable_cols = [
    "business_name",
    "city",
    "website_status",
    "priority_score",
    "website_url",
    "email",
    "website_notes",
    "personalization_reason",
    "outreach_email_subject",
    "outreach_email_body",
    "approved_to_send",
    "rejected",
    "sent_status",
]

edited_df = st.data_editor(
    filtered_df[editable_cols],
    use_container_width=True,
    num_rows="dynamic",
    column_config={
        "website_url": st.column_config.LinkColumn("Website"),
        "outreach_email_body": st.column_config.TextColumn("Email body", width="large"),
    },
)

if st.button("Save review changes"):
    base_df = df.set_index(["business_name", "email"], drop=False)
    updates = edited_df.set_index(["business_name", "email"], drop=False)
    for key, row in updates.iterrows():
        if key in base_df.index:
            for col in editable_cols:
                base_df.at[key, col] = row[col]
    merged = base_df.reset_index(drop=True)
    save_leads([Lead.from_dict(r) for r in merged.to_dict(orient="records")])
    st.success("Saved review edits.")

st.subheader("Approval gate")
confirm = st.text_input("Type 'send' to unlock sending approved leads", value="")
if st.button("Send approved now"):
    if confirm.strip().lower() != "send":
        st.error("Send blocked: type 'send' exactly to continue.")
    else:
        current_leads = load_leads()
        sent, skipped = send_approved_leads(current_leads, config)
        save_leads(current_leads)
        st.success(f"Send complete. Sent={sent}, Skipped={skipped}")

st.subheader("Sent log")
if Path(SENT_LOG_CSV).exists():
    sent_df = pd.read_csv(SENT_LOG_CSV)
    st.dataframe(sent_df, use_container_width=True)
else:
    st.caption("No sent log yet.")
