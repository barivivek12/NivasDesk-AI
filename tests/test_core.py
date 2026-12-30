from backend.app.guardrails import mask_pii, evaluate_risk
from backend.app.database import init_db, get_connection
from backend.app.deduplicator import check_duplicate

def test_pii_masking():
    raw = "bhai 304 tap leak ho raha hai my name is Ravi call +91 9876543210"
    masked = mask_pii(raw)
    assert "9876543210" not in masked
    assert "[PHONE_REDACTED]" in masked
    assert "[NAME_REDACTED]" in masked

def test_risk_flags():
    ticket_missing_room = {"room_number": None, "confidence_score": 0.65}
    needs_review, reasons = evaluate_risk(ticket_missing_room, is_duplicate=True)
    assert needs_review is True
    assert "Missing room number" in reasons
    assert "Possible 24h duplicate report" in reasons

def test_24h_deduplicator():
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tickets WHERE ticket_id = 'ND-TEST01'")
    cur.execute(
        """
        INSERT INTO tickets (
            ticket_id, masked_text, room_number, block, category, urgency,
            confidence_score, english_summary, resident_reply_draft, vendor_dispatch_draft, status
        ) VALUES ('ND-TEST01', 'test', '999', 'A', 'Plumbing', 'High', 0.95, 'sum', 'rep', 'ven', 'PENDING_APPROVAL')
        """
    )
    conn.commit()
    conn.close()

    is_dup, dup_id = check_duplicate("999", "A", "Plumbing")
    assert is_dup is True
    assert dup_id == "ND-TEST01"
