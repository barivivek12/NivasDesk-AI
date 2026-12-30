# Data Handling, Anonymization & Cleaning Pipeline — NivasDesk AI

## 1. Raw Input Characteristics
Resident maintenance messages collected from hostel WhatsApp channels exhibit five real-world anomalies:
- **Code-Mixed Trilingual Text:** Telugu (`"304 గదిలో ట్యాప్ లీక్"`), Tenglish (`"304 room lo fan tiragatledu"`), Hindi/Hinglish (`"bhai 304 washroom ka tap leak ho raha hai"`), and English.
- **Missing Metadata:** ~22% of messages omit either the `room_number` or `block` (e.g., `"washroom lo water ravatledu morning nundi"`).
- **Formatting & Spelling Noise:** Missing punctuation, shorthand (`pls`, `msg`, `net`), and inconsistent room formats (`B-210`, `b block 310`, `room 105`).
- **Duplicate Reports:** Multiple roommates or floor residents reporting the exact same Wi-Fi or plumbing outage within hours.
- **Embedded PII:** Students frequently include their 10-digit mobile numbers (`+91` / `98765...`) or names at the end of complaints.

## 2. Pre-Processing & Privacy Rules (`backend/app/guardrails.py`)
Before any message is persisted to SQLite or sent to the LLM:
1. **Whitespace & Control Character Normalization:** Leading/trailing whitespace is stripped (`raw_text.strip()`).
2. **Regex Phone Redaction:** Indian mobile numbers matching `(\+91[\-\s]?)?[6-9]\d{9}` are replaced with `[PHONE_REDACTED]`.
3. **Email & Name Redaction:** Email patterns and explicit name introductions (`my name is ...`, `this is ...`) are scrubbed to `[EMAIL_REDACTED]` and `[NAME_REDACTED]`.
4. **Zero-Guessing Policy:** If a room number is absent after cleaning, the LLM is instructed to return `null` rather than hallucinating a number, triggering a `Missing room number` guardrail flag.
