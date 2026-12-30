# Evaluation Report — NivasDesk AI (V1 vs. V2)

## 1. Benchmark Setup
- **Dataset:** `evals/dataset_v1.jsonl` (50 labelled trilingual complaints across English, Telugu/Tenglish, and Hindi/Hinglish).
- **Model:** `gemini-2.5-flash` with strict Pydantic JSON schema enforcement (`temperature=0.1`).
- **Evaluation Script:** `evals/run_eval.py` measuring exact-match accuracy on `room_number`, `category`, and `urgency`, plus per-call latency and estimated USD cost.

## 2. Version Comparison Results

| Metric | Version 1 (Baseline Prompt) | Version 2 (Hostel SLA Rules) | Change (V1 → V2) |
| :--- | :---: | :---: | :---: |
| **Dataset Size** | 50 cases | 50 cases | — |
| **Room Extraction Accuracy** | 100.0% | **100.0%** | 0.0% |
| **Category Classification Accuracy** | 100.0% | **100.0%** | 0.0% |
| **Urgency Classification Accuracy** | 56.0% | **80.0%** | **+24.0%** |
| **Overall Field Accuracy** | 85.33% | **93.33%** | **+8.00%** |
| **Total Failures (out of 50 cases)** | 22 cases | **10 cases** | **-12 failures** |
| **Average Latency per Request** | 2943.84 ms | 3144.71 ms | +200.87 ms |
| **Total Cost (50 API Calls)** | $0.002223 | $0.002552 | +$0.000329 |

## 3. Honest Failure Case Analysis (Remaining 10 Cases in V2)
1. **Borderline Urgency Escalation (e.g., Case #2 & #8):** Messages mentioning online class disruption (`"cant attend online class"`) or water dripping onto a bed (`"ac water dripping on bed"`) were classified as `High` urgency by the model even when labeled `Medium` in ground truth.
   - **Mitigation:** Human-in-the-loop approval UI allows the warden to downgrade urgency in one click before syncing to Notion.
2. **Minor Lighting/Fixture Ambiguity (e.g., Case #7 & #23):** Fused or blinking tubelights were occasionally rated `Medium` instead of `Low`.
   - **Next Step (V3):** Add explicit few-shot examples for lighting fixtures and AC condensation drips in the system prompt.
