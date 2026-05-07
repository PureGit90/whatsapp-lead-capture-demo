import streamlit as st
import pandas as pd
from datetime import datetime
import random
import time

st.set_page_config(
    page_title="WhatsApp Lead Capture — Live Demo",
    page_icon="💬",
    layout="wide"
)

st.markdown("""
<style>
.lead-card {
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
    padding: 12px 16px;
    border-radius: 6px;
    margin: 8px 0;
}
.alert-card {
    background: #fefce8;
    border-left: 4px solid #eab308;
    padding: 12px 16px;
    border-radius: 6px;
    margin: 8px 0;
}
.stat-number {
    font-size: 2rem;
    font-weight: 700;
    color: #15803d;
}
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 600;
}
.badge-meta { background: #dbeafe; color: #1d4ed8; }
.badge-web  { background: #fce7f3; color: #be185d; }
</style>
""", unsafe_allow_html=True)

# Session state for persistent lead log
if "leads" not in st.session_state:
    st.session_state.leads = pd.DataFrame(columns=[
        "Timestamp", "Name", "Phone", "Source", "Message", "Routed To", "Alert Sent"
    ])
if "alerts" not in st.session_state:
    st.session_state.alerts = []

# ── Helpers ──────────────────────────────────────────────────────────────────
SOURCE_ROUTING = {
    "Meta Ads (Facebook/Instagram)": "ads-team@lawfirm.com · Slack #leads-ads",
    "Website Chat Widget": "intake@lawfirm.com · Slack #leads-web",
}

def route_lead(source: str, name: str, phone: str) -> str:
    return SOURCE_ROUTING.get(source, "intake@lawfirm.com")

def build_alert(name: str, phone: str, source: str, message: str) -> dict:
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "text": (
            f"🔔 NEW LEAD — {name}\n"
            f"📱 {phone} | Source: {source}\n"
            f"💬 \"{message[:80]}{'...' if len(message) > 80 else ''}\"\n"
            f"→ Routed to: {route_lead(source, name, phone)}"
        ),
    }

# ── Layout ───────────────────────────────────────────────────────────────────
st.title("💬 WhatsApp Lead Capture — Real-Time Demo")
st.caption("Simulates the full pipeline: WhatsApp message received → logged → sales team alerted instantly.")

col_form, col_feed = st.columns([1, 1.4], gap="large")

# ── LEFT: Simulate Incoming Lead ─────────────────────────────────────────────
with col_form:
    st.subheader("Incoming WhatsApp Message")
    st.markdown("_Normally triggered by Twilio/WhatsApp webhook — this form simulates that event._")

    with st.form("lead_form", clear_on_submit=True):
        name    = st.text_input("Contact Name", placeholder="Maria Johnson")
        phone   = st.text_input("Phone Number", placeholder="+1 801 555 0192")
        source  = st.selectbox("Lead Source", list(SOURCE_ROUTING.keys()))
        message = st.text_area(
            "WhatsApp Message",
            placeholder="Hi, I was injured in a car accident last week and need help...",
            height=110,
        )
        submitted = st.form_submit_button("⚡ Capture Lead", use_container_width=True, type="primary")

    if submitted:
        if not name or not phone or not message:
            st.warning("Please fill in all fields to simulate a lead.")
        else:
            ts       = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            routed   = route_lead(source, name, phone)
            alert    = build_alert(name, phone, source, message)
            new_row  = {
                "Timestamp": ts, "Name": name, "Phone": phone,
                "Source": source, "Message": message,
                "Routed To": routed, "Alert Sent": "✅ Yes"
            }
            st.session_state.leads = pd.concat(
                [pd.DataFrame([new_row]), st.session_state.leads], ignore_index=True
            )
            st.session_state.alerts.insert(0, alert)
            st.success(f"Lead captured and routed in < 1s")

    # Stats
    st.divider()
    st.subheader("Pipeline Stats")
    total   = len(st.session_state.leads)
    meta_ct = len(st.session_state.leads[st.session_state.leads["Source"].str.startswith("Meta")]) if total else 0
    web_ct  = total - meta_ct

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Leads", total)
    c2.metric("Meta Ads", meta_ct)
    c3.metric("Website", web_ct)

    if total:
        st.markdown("**Source Breakdown**")
        chart_data = st.session_state.leads["Source"].value_counts().rename_axis("Source").reset_index(name="Count")
        st.bar_chart(chart_data.set_index("Source"))

# ── RIGHT: Live Feed + Alerts ─────────────────────────────────────────────────
with col_feed:
    st.subheader("🔔 Sales Team Alerts")
    st.caption("Sent via Slack + Email the instant a lead arrives — zero delay.")

    if not st.session_state.alerts:
        st.info("No alerts yet. Submit a lead on the left to see it appear here instantly.")
    else:
        for a in st.session_state.alerts[:5]:
            st.markdown(
                f'<div class="alert-card"><code style="font-size:0.7rem">{a["time"]}</code><br>'
                f'<pre style="margin:6px 0 0;white-space:pre-wrap;font-size:0.82rem">{a["text"]}</pre></div>',
                unsafe_allow_html=True
            )

    st.divider()
    st.subheader("📋 Lead Log — Google Sheets Sync")
    st.caption("Every lead written to Google Sheets in real time — sales team sees it immediately.")

    if st.session_state.leads.empty:
        st.info("Lead log is empty. Captured leads appear here and sync to Google Sheets.")
    else:
        display_df = st.session_state.leads[["Timestamp","Name","Phone","Source","Alert Sent"]].copy()
        display_df["Source"] = display_df["Source"].str.replace("Meta Ads (Facebook/Instagram)", "Meta Ads").str.replace("Website Chat Widget", "Website")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

# ── Architecture sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.header("How It Works")
    st.markdown("""
**Trigger**
WhatsApp message received via Twilio/360dialog webhook

**Routing**
n8n workflow parses source tag from message metadata:
- Meta Ads → Ads intake queue
- Website → General intake queue

**Output (< 1 second)**
- Row written to Google Sheets
- Slack message to `#leads` channel
- Email to assigned rep

**No leads get lost**
Every message is logged even if the rep is offline. Retry logic ensures delivery.

**Stack**
`n8n` · `Twilio WhatsApp API` · `Google Sheets` · `Slack API`

---
**This demo** simulates the webhook trigger. In production, real WhatsApp messages fire automatically.
""")

    if st.button("🔄 Clear Demo Data"):
        st.session_state.leads    = pd.DataFrame(columns=["Timestamp","Name","Phone","Source","Message","Routed To","Alert Sent"])
        st.session_state.alerts   = []
        st.rerun()
