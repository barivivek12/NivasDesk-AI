import os
import time
from typing import Literal, Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import BaseModel, Field
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

load_dotenv()


class MaintenanceTicket(BaseModel):
    room_number: Optional[str] = Field(
        description="Extracted room number digits only (e.g. '304'), or null if missing."
    )
    block: Optional[Literal["A", "B", "C"]] = Field(
        description="Hostel block A, B, or C, or null if not mentioned."
    )
    category: Literal["Plumbing", "Electrical", "Wi-Fi", "Housekeeping", "Other"]
    urgency: Literal["High", "Medium", "Low"]
    confidence_score: float = Field(
        description="Confidence from 0.0 to 1.0. Lower below 0.75 if room_number is missing or text is ambiguous."
    )
    english_summary: str = Field(
        description="Clean 1-sentence English summary of the issue."
    )
    resident_reply_draft: str = Field(
        description="Polite short status reply for the student."
    )
    vendor_dispatch_draft: str = Field(
        description="Short action instruction for the maintenance technician."
    )


@retry(
    retry=retry_if_exception_type(APIError),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=2, min=2, max=16),
    reraise=True,
)
def _call_gemini(
    client: genai.Client, model_name: str, raw_text: str, system_instruction: str
):
    return client.models.generate_content(
        model=model_name,
        contents=f"Complaint message: {raw_text}",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=MaintenanceTicket,
            temperature=0.1,
        ),
    )


def extract_complaint(raw_text: str, prompt_version: str = "v1") -> dict:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    if prompt_version == "v1":
        system_instruction = "Extract hostel maintenance complaint details into JSON."
    else:
        system_instruction = (
            "You are a hostel maintenance triage assistant parsing Telugu, Hindi, English, Tenglish, and Hinglish messages. "
            "Extract room_number (digits only, null if absent—never guess), block (A/B/C or null), category, urgency "
            "(High for water leaks, sparks, power outage, broken locks, or urgent exams; Medium for fan/wifi/geyser; Low for routine cleaning/slow net), "
            "and confidence_score (<0.75 if room_number is null)."
        )

    start_time = time.perf_counter()
    used_model = "gemini-2.5-flash"

    try:
        response = _call_gemini(client, used_model, raw_text, system_instruction)
    except APIError:
        used_model = "gemini-2.5-flash-lite"
        response = _call_gemini(client, used_model, raw_text, system_instruction)

    latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

    parsed = MaintenanceTicket.model_validate_json(response.text)
    usage = response.usage_metadata
    in_tokens = usage.prompt_token_count or 0
    out_tokens = usage.candidates_token_count or 0
    est_cost_usd = round((in_tokens * 0.075 + out_tokens * 0.30) / 1_000_000, 6)

    return {
        "ticket": parsed.model_dump(),
        "telemetry": {
            "model": used_model,
            "prompt_version": prompt_version,
            "latency_ms": latency_ms,
            "input_tokens": in_tokens,
            "output_tokens": out_tokens,
            "estimated_cost_usd": est_cost_usd,
        },
    }
