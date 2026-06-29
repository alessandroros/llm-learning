from typing import List, Dict
from pathlib import Path
import re

DATA_DIR = Path("data")

def load_docs_from_data_dir() -> List[Dict]:
    docs: List[Dict] = []
    if not DATA_DIR.exists():
        return docs

    for p in DATA_DIR.glob("**/*"):
        if p.is_file() and p.suffix.lower() in {".txt", ".md"}:
            text = p.read_text(encoding="utf-8", errors="ignore").strip()
            if text:
                docs.append({
                    "id": p.stem.upper(),
                    "title": p.name,
                    "text": text
                })
    return docs

def simple_retrieve(query: str, docs: List[Dict], k: int = 3) -> List[Dict]:
    q_terms = set(re.findall(r"\w+", query.lower()))
    scored = []

    for d in docs:
        d_terms = set(re.findall(r"\w+", (d["title"] + " " + d["text"]).lower()))
        score = len(q_terms.intersection(d_terms))
        scored.append((score, d))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for s, d in scored[:k] if s > 0]

def build_context(docs: List[Dict]) -> str:
    if not docs:
        return "No supporting documents found."
    return "\n\n".join(
        [f"[{d['id']}] {d['title']}\n{d['text'][:1500]}" for d in docs]
    )