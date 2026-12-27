import re
from typing import List, Tuple


def mask_pii(text: str) -> str:
    text = re.sub(r"(\+91[\-\s]?)?[6-9]\d{9}", "[PHONE_REDACTED]", text)
    text = re.sub(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[EMAIL_REDACTED]", text
    )
    text = re.sub(
        r"(?i)\b(my name is|i am|this is|naam)\s+[A-Za-z]+",
        r"\1 [NAME_REDACTED]",
        text,
    )
    return text


def evaluate_risk(ticket: dict, is_duplicate: bool) -> Tuple[bool, List[str]]:
    reasons = []
    if not ticket.get("room_number"):
        reasons.append("Missing room number")
    if ticket.get("confidence_score", 0.0) < 0.80:
        reasons.append(f"Low confidence ({ticket.get('confidence_score')})")
    if is_duplicate:
        reasons.append("Possible 24h duplicate report")
    return (len(reasons) > 0), reasons
