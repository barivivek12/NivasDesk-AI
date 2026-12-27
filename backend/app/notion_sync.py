import os
from dotenv import load_dotenv
from notion_client import Client
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def sync_ticket_to_notion(ticket_id: str, ticket: dict, is_duplicate: bool = False) -> str:
    notion = Client(auth=os.getenv("NOTION_API_KEY"))
    database_id = os.getenv("NOTION_DATABASE_ID")

    status_label = "Duplicate Flagged" if is_duplicate else "Open"
    block_label = f"Block {ticket['block']}" if ticket.get("block") else "Unknown"

    response = notion.pages.create(
        parent={"database_id": database_id},
        properties={
            "Ticket ID": {"title": [{"text": {"content": ticket_id}}]},
            "Room": {"rich_text": [{"text": {"content": ticket.get("room_number") or "Missing"}}]},
            "Block": {"rich_text": [{"text": {"content": block_label}}]},
            "Category": {"rich_text": [{"text": {"content": ticket["category"]}}]},
            "Urgency": {"rich_text": [{"text": {"content": ticket["urgency"]}}]},
            "Status": {"rich_text": [{"text": {"content": status_label}}]},
            "Summary": {"rich_text": [{"text": {"content": ticket["english_summary"]}}]},
        },
    )
    return response["url"]
