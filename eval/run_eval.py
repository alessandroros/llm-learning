import json
import requests
from pathlib import Path

API_URL = "http://127.0.0.1:8000/chat_structured"
MODEL = "qwen2.5:7b"

# Simple eval set: add your own domain questions
EVAL_QUESTIONS = [
    "Shipment delayed at customs. What should happen first?",
    "What is the process for temperature excursion?",
    "Who should be notified during customs delay?",
    "How to handle a question not covered by SOP documents?"
]

def score_result(question: str, response_json: dict) -> dict:
    # Very basic checks (expand later)
    answer = response_json.get("answer", "")
    confidence = response_json.get("confidence", 0)
    citations = response_json.get("citations", [])

    valid = isinstance(answer, str) and len(answer) > 0
    conf_ok = isinstance(confidence, (int, float)) and 0 <= confidence <= 1
    cites_ok = isinstance(citations, list)

    return {
        "question": question,
        "valid_answer": valid,
        "valid_confidence": conf_ok,
        "valid_citations": cites_ok,
        "confidence": confidence,
        "citations": citations,
    }

def main():
    results = []
    for q in EVAL_QUESTIONS:
        payload = {"message": q, "model": MODEL, "temperature": 0}
        r = requests.post(API_URL, json=payload, timeout=180)
        item = {"question": q, "status_code": r.status_code}

        if r.status_code == 200:
            data = r.json()
            item["response"] = data
            item["checks"] = score_result(q, data)
        else:
            item["error"] = r.text

        results.append(item)

    out = Path("eval/results.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2), encoding="utf-8")

    total = len(results)
    ok = sum(1 for x in results if x["status_code"] == 200)
    print(f"Eval completed: {ok}/{total} successful. Results -> {out}")

if __name__ == "__main__":
    main()