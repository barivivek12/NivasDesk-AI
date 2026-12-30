Problem Statement — NivasDesk AI


Summary

NivasDesk AI is an AI-powered hostel and PG maintenance complaint triage assistant that converts unstructured resident messages across Telugu, Hindi, and English (including Hinglish, Tenglish, typos, and incomplete room details) into structured, deduplicated maintenance tickets. It classifies issue categories (plumbing, electrical, Wi-Fi, housekeeping), assigns urgency levels, flags duplicate reports for the same room or floor, and drafts vendor/resident status updates. Every ticket goes through mandatory human-in-the-loop approval by the hostel warden before syncing to a live Notion maintenance database, with built-in PII masking, low-confidence flagging, and cost/latency observability to reduce manual triage time and missed urgent repairs.

Target User & Current Pain

• Proxy User: Hostel Warden / Facility Caretaker managing residential maintenance operations.
• Current Workflow & Pain: Residents send 25–40 unstructured maintenance complaints daily via WhatsApp in Telugu, Hindi, and English (often with missing room numbers, spelling typos, or multiple students reporting the same Wi-Fi/water issue). Manually reading, deduplicating, prioritizing urgent repairs, and logging 20 complaints into a tracker takes ~30 minutes and causes duplicate technician dispatches or delayed urgent fixes.

Agreed Success Metric (Before Building)

• Primary Metric: Reduce manual triage and logging time per 20 complaints by >65% (from ~30 minutes baseline to under 10 minutes).
• Quality & Safety Target: Achieve ≥90% extraction accuracy across a 50+ case trilingual evaluation dataset with 0 unapproved external writes to Notion.