# WhatsApp Lead Capture — Live Demo

Real-time WhatsApp lead routing for a law firm. Built for:
[WhatsApp API + Zapier/Make Automation Expert](https://www.upwork.com/jobs/~022052091283358820786)

## What It Does

Simulates the full lead pipeline:
1. WhatsApp message arrives (via Twilio/360dialog webhook)
2. Lead is parsed and source-tagged (Meta Ads vs Website)
3. Row written to Google Sheets instantly
4. Slack alert + email fired to the correct sales rep (< 2 seconds)

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Production Stack

- **Webhook receiver:** n8n (self-hosted or cloud)
- **WhatsApp API:** Twilio WhatsApp Business API or 360dialog
- **Routing logic:** n8n workflow with source-tag conditional branches
- **Output 1:** Google Sheets via n8n Google Sheets node
- **Output 2:** Slack via n8n Slack node
- **Output 3:** Email via n8n Gmail/SMTP node

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit demo simulating the full pipeline |
| `workflow.md` | Mermaid architecture diagram |
| `requirements.txt` | Python dependencies |
