# Operational Runbook & Known Limitations — NivasDesk AI

## 1. Local Setup (Under 5 Minutes)
1. Clone the repository and install dependencies:
   ```bash
   git clone https://github.com
   cd NivasDesk-AI
   python -m pip install -r requirements.txt
   ```
2. Configure `.env` with `GEMINI_API_KEY`, `NOTION_API_KEY`, `NOTION_DATABASE_ID`, `WARDEN_USER`, and `WARDEN_PASS`.
3. Start FastAPI (`uvicorn backend.app.main:app --port 8000`) and Streamlit (`streamlit run frontend/app.py --server.port 8501`).

## 2. Failure Recovery & Troubleshooting
- **Gemini 503 / 429 Rate Limit Spike:** `llm_extractor.py` automatically retries up to 4 times with exponential backoff and falls back from `gemini-2.5-flash` to `gemini-2.5-flash-lite`.
- **Notion API Timeout / Error:** Tickets remain safely queued in SQLite (`PENDING_APPROVAL`) with zero data loss; re-clicking **Approve & Sync** retries up to 3 times via `tenacity`.
- **Secret Rotation:** Update keys in `.env` (or cloud environment variables) and restart the container.

## 3. Known Limitations
- **Manual Copy-Paste WhatsApp Intake:** Currently requires pasting WhatsApp messages or chat exports rather than live WhatsApp Business Webhook ingestion (planned for Phase 2).
- **24-Hour Exact Room/Category Deduplication:** Duplicate matching checks the same `room_number` + `category` within 24 hours; floor-wide Wi-Fi outages reported without room numbers rely on warden review flags.
