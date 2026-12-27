import json
import os
import secrets
import uuid
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel

from backend.app.database import get_connection, init_db
from backend.app.deduplicator import check_duplicate
from backend.app.guardrails import evaluate_risk, mask_pii
from backend.app.llm_extractor import extract_complaint
from backend.app.notion_sync import sync_ticket_to_notion
from backend.app.telemetry import get_telemetry_summary, log_llm_call

load_dotenv()
init_db()

app = FastAPI(title="NivasDesk AI API", version="1.0.0")
security = HTTPBasic()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def verify_warden(credentials: HTTPBasicCredentials = Depends(security)):
    expected_user = os.getenv("WARDEN_USER", "warden")
    expected_pass = os.getenv("WARDEN_PASS", "nivasdesk123")
    correct_user = secrets.compare_digest(credentials.username, expected_user)
    correct_pass = secrets.compare_digest(credentials.password, expected_pass)
    if not (correct_user and correct_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid warden credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


class ComplaintInput(BaseModel):
    raw_text: str


class TicketUpdateInput(BaseModel):
    room_number: Optional[str] = None
    block: Optional[str] = None
    category: str
    urgency: str


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "NivasDesk AI"}


@app.post("/ingest")
def ingest_complaint(payload: ComplaintInput, user: str = Depends(verify_warden)):
    request_id = f"REQ-{uuid.uuid4().hex[:8].upper()}"
    masked_text = mask_pii(payload.raw_text.strip())

    try:
        extraction = extract_complaint(masked_text, prompt_version="v2")
        ticket = extraction["ticket"]
        tel = extraction["telemetry"]

        log_llm_call(
            request_id=request_id,
            model=tel["model"],
            prompt_version=tel["prompt_version"],
            latency_ms=tel["latency_ms"],
            input_tokens=tel["input_tokens"],
            output_tokens=tel["output_tokens"],
            estimated_cost_usd=tel["estimated_cost_usd"],
            status="SUCCESS",
        )
    except Exception as e:
        log_llm_call(
            request_id=request_id,
            model="gemini-2.5-flash",
            prompt_version="v2",
            latency_ms=0.0,
            input_tokens=0,
            output_tokens=0,
            estimated_cost_usd=0.0,
            status="ERROR",
            error_message=str(e),
        )
        raise HTTPException(status_code=502, detail=f"LLM extraction failed: {str(e)}")

    is_dup, dup_of = check_duplicate(
        ticket.get("room_number"), ticket.get("block"), ticket["category"]
    )
    needs_review, reasons = evaluate_risk(ticket, is_dup)

    ticket_id = f"ND-{uuid.uuid4().hex[:6].upper()}"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO tickets (
            ticket_id, masked_text, room_number, block, category, urgency,
            confidence_score, english_summary, resident_reply_draft, vendor_dispatch_draft,
            is_duplicate, duplicate_of, needs_review, review_reasons, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING_APPROVAL')
        """,
        (
            ticket_id,
            masked_text,
            ticket.get("room_number"),
            ticket.get("block"),
            ticket["category"],
            ticket["urgency"],
            ticket["confidence_score"],
            ticket["english_summary"],
            ticket["resident_reply_draft"],
            ticket["vendor_dispatch_draft"],
            int(is_dup),
            dup_of,
            int(needs_review),
            json.dumps(reasons),
        ),
    )
    conn.commit()
    conn.close()

    return {
        "ticket_id": ticket_id,
        "masked_text": masked_text,
        "extracted": ticket,
        "guardrails": {
            "is_duplicate": is_dup,
            "duplicate_of": dup_of,
            "needs_review": needs_review,
            "review_reasons": reasons,
        },
        "telemetry": tel,
    }


@app.get("/tickets")
def list_tickets(user: str = Depends(verify_warden)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tickets ORDER BY created_at DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    for r in rows:
        r["review_reasons"] = json.loads(r["review_reasons"] or "[]")
    return {"tickets": rows}


@app.post("/tickets/{ticket_id}/approve")
def approve_ticket(
    ticket_id: str,
    edits: Optional[TicketUpdateInput] = None,
    user: str = Depends(verify_warden),
):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Ticket not found")

    ticket_data = dict(row)
    if edits:
        ticket_data["room_number"] = edits.room_number
        ticket_data["block"] = edits.block
        ticket_data["category"] = edits.category
        ticket_data["urgency"] = edits.urgency

    try:
        notion_url = sync_ticket_to_notion(
            ticket_id=ticket_id,
            ticket=ticket_data,
            is_duplicate=bool(ticket_data["is_duplicate"]),
        )
    except Exception as e:
        conn.close()
        raise HTTPException(
            status_code=502, detail=f"Notion sync failed after retries: {str(e)}"
        )

    cur.execute(
        """
        UPDATE tickets
        SET room_number = ?, block = ?, category = ?, urgency = ?,
            status = 'SYNCED_TO_NOTION', notion_url = ?
        WHERE ticket_id = ?
        """,
        (
            ticket_data["room_number"],
            ticket_data["block"],
            ticket_data["category"],
            ticket_data["urgency"],
            notion_url,
            ticket_id,
        ),
    )
    conn.commit()
    conn.close()

    return {
        "status": "SYNCED_TO_NOTION",
        "ticket_id": ticket_id,
        "notion_url": notion_url,
        "resident_reply_draft": ticket_data["resident_reply_draft"],
        "vendor_dispatch_draft": ticket_data["vendor_dispatch_draft"],
    }


@app.post("/tickets/{ticket_id}/reject")
def reject_ticket(ticket_id: str, user: str = Depends(verify_warden)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tickets SET status = 'REJECTED' WHERE ticket_id = ?", (ticket_id,)
    )
    conn.commit()
    conn.close()
    return {"status": "REJECTED", "ticket_id": ticket_id}


@app.get("/metrics")
def metrics(user: str = Depends(verify_warden)):
    return get_telemetry_summary()
