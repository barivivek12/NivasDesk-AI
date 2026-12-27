from typing import Optional, Tuple
from backend.app.database import get_connection


def check_duplicate(
    room_number: Optional[str], block: Optional[str], category: str
) -> Tuple[bool, Optional[str]]:
    if not room_number:
        return False, None

    conn = get_connection()
    cur = conn.cursor()

    if block:
        cur.execute(
            """
            SELECT ticket_id FROM tickets
            WHERE room_number = ? AND (block = ? OR block IS NULL)
              AND category = ?
              AND status IN ('PENDING_APPROVAL', 'SYNCED_TO_NOTION')
              AND created_at >= datetime('now', '-24 hours')
            ORDER BY created_at ASC LIMIT 1
            """,
            (room_number, block, category),
        )
    else:
        cur.execute(
            """
            SELECT ticket_id FROM tickets
            WHERE room_number = ? AND category = ?
              AND status IN ('PENDING_APPROVAL', 'SYNCED_TO_NOTION')
              AND created_at >= datetime('now', '-24 hours')
            ORDER BY created_at ASC LIMIT 1
            """,
            (room_number, category),
        )

    row = cur.fetchone()
    conn.close()

    if row:
        return True, row["ticket_id"]
    return False, None
