# WhatsApp Lead Capture — Workflow

```mermaid
graph LR
    A["Trigger: WhatsApp message\nreceived via webhook\n(Twilio / 360dialog)"] --> B["Input: Lead data\nName, Phone, Message,\nSource tag from Meta Ads\nor Website widget"]
    B --> C["Processing: n8n workflow\nParses source tag\nRoutes to correct team\nFormats alert payload"]
    C --> D["Output: 3 simultaneous\n① Google Sheets row\n② Slack message to rep\n③ Email notification"]
    D --> E["Verify: Lead count log\nSlack delivery receipt\nSheets row timestamp"]
```

## Flow Detail

| Layer | What Happens |
|-------|-------------|
| **Trigger** | WhatsApp business account receives message; Twilio fires POST to n8n webhook URL |
| **Input** | Webhook payload includes: sender phone, message body, timestamp, source metadata (Meta Ads campaign ID or website origin) |
| **Processing** | n8n parses source → assigns routing rule → formats Slack block and Sheets row → fires all 3 outputs in parallel |
| **Output** | Google Sheets row (permanent record), Slack alert to `#leads-ads` or `#leads-web`, email to assigned intake rep |
| **Verification** | Row count in Sheets increments; Slack shows delivery ✓; daily digest email summarizes lead volume |

## Latency

Webhook receipt → all 3 outputs delivered: **< 2 seconds** end-to-end.
