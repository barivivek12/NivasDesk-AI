import json
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from backend.app.llm_extractor import extract_complaint

def run_evaluation(version: str = "v1"):
    dataset_path = Path("evals/dataset_v1.jsonl")
    cases = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8").splitlines()]

    total = len(cases)
    room_correct = 0
    cat_correct = 0
    urg_correct = 0
    latencies = []
    total_cost = 0.0
    failures = []

    print(f"Running {version.upper()} evaluation on {total} trilingual test cases...")

    for case in cases:
        result = extract_complaint(case["text"], prompt_version=version)
        pred = result["ticket"]
        exp = case["expected"]
        tel = result["telemetry"]

        latencies.append(tel["latency_ms"])
        total_cost += tel["estimated_cost_usd"]

        r_ok = (pred["room_number"] == exp["room_number"])
        c_ok = (pred["category"] == exp["category"])
        u_ok = (pred["urgency"] == exp["urgency"])

        room_correct += int(r_ok)
        cat_correct += int(c_ok)
        urg_correct += int(u_ok)

        if not (r_ok and c_ok and u_ok):
            failures.append({"id": case["id"], "text": case["text"], "expected": exp, "predicted": pred})

        # Free-tier rate limit protection (~15 RPM -> 4.2s delay)
        time.sleep(4.2)

    report = {
        "version": version,
        "dataset_size": total,
        "room_accuracy_pct": round((room_correct / total) * 100, 2),
        "category_accuracy_pct": round((cat_correct / total) * 100, 2),
        "urgency_accuracy_pct": round((urg_correct / total) * 100, 2),
        "overall_field_accuracy_pct": round(((room_correct + cat_correct + urg_correct) / (total * 3)) * 100, 2),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
        "total_estimated_cost_usd": round(total_cost, 6),
        "failure_count": len(failures),
        "sample_failures": failures[:5],
    }

    out_path = Path(f"evals/results_{version}.json")
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
    run_evaluation(ver)
