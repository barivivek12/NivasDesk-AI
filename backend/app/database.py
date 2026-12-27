import sqlite3
from pathlib import Path

DB_PATH = Path("nivasdesk.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            masked_text TEXT NOT NULL,
            room_number TEXT,
            block TEXT,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            english_summary TEXT NOT NULL,
            resident_reply_draft TEXT NOT NULL,
            vendor_dispatch_draft TEXT NOT NULL,
            is_duplicate INTEGER DEFAULT 0,
            duplicate_of TEXT,
            needs_review INTEGER DEFAULT 0,
            review_reasons TEXT,
            status TEXT DEFAULT 'PENDING_APPROVAL',
            notion_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id TEXT NOT NULL,
            model TEXT NOT NULL,
            prompt_version TEXT NOT NULL,
            latency_ms REAL NOT NULL,
            input_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            estimated_cost_usd REAL NOT NULL,
            status TEXT NOT NULL,
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
