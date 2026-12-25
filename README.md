NivasDesk AI 

An AI-powered hostel and PG maintenance complaint triage assistant built to convert messy resident messages across Telugu, Hindi, and English (including Tenglish, Hinglish, typos, and missing room details) into structured, deduplicated maintenance tickets with mandatory human-in-the-loop approval and Notion database integration.

Problem Statement

Hostel wardens and caretakers receive 25–40 unstructured maintenance complaints daily via WhatsApp and text messages. Manually reading code-mixed messages, extracting room numbers, filtering duplicate reports for the same room or floor, prioritizing urgent repairs, and logging them into trackers consumes ~30 minutes per 20 complaints and causes duplicate technician dispatches.

Architecture & Guardrails

• Trilingual Structured Extraction: Uses Google Gemini 2.5 Flash with strict Pydantic JSON schemas (room_number, block, category, urgency, missing_fields, confidence_score) to parse Telugu, Hindi, English, Tenglish, and Hinglish inputs.
• Deterministic Duplicate Detection: Checks SQLite ticket history to flag repeat complaints for the same room or floor within a 24-hour window in <2 ms without burning extra LLM tokens.
• Human-in-the-Loop Approval: Mandatory warden review screen before syncing approved pages to a Notion maintenance database via the Notion REST API (with exponential backoff retries); low-confidence or missing-room tickets are flagged automatically.
• Privacy & Observability: Masks student names and phone numbers (PII) in logs and tracks per-request latency, token count, estimated cost, and error counts in SQLite.



21-Day Sprint Progress

• [x] Week 1 – Phase 1: Problem framing, GitHub setup & discovery preparation
• [ ] Week 1 – Phase 2: Discovery sessions completed, success metric agreed & JSON schema finalized
• [ ] Week 1 – Phase 3: 50+ case trilingual messy dataset & Version 1 baseline evaluation
• [ ] Week 2 – Phase 1: Backend extraction pipeline, duplicate logic & PII masking
• [ ] Week 2 – Phase 2: Warden approval UI, Notion API sync & observability logs
• [ ] Week 2 – Phase 3: Dockerization, GitHub Actions CI & live cloud deployment
• [ ] Week 3 – Phase 1–3: Proxy user testing, V2 iteration, demo video & case study
