# GenAI Logistics Lab

A lightweight **RAG (Retrieval-Augmented Generation)** API for logistics operations, powered by a local [Ollama](https://ollama.com/) model. Ask questions about your Standard Operating Procedures (SOPs) and get grounded, cited answers — entirely on-premise, no cloud required.

---

## Features

- **`/chat`** — Free-form chat with a locally running LLM
- **`/chat_structured`** — RAG pipeline that retrieves relevant SOP documents and returns a structured JSON answer with confidence score and citations
- **Keyword-based retrieval** over plain `.md` / `.txt` files in `data/`
- **Structured output** enforced via Ollama's JSON mode and Pydantic validation
- **Evaluation suite** to batch-test the API against a set of domain questions

---

## Project Structure

```
llm/
├── app/
│   ├── main.py            # FastAPI app & endpoints
│   ├── ollama_client.py   # Ollama HTTP client
│   ├── rag.py             # Document loading & keyword retrieval
│   └── schemas.py         # Pydantic response models
├── data/
│   ├── customs_delay_sop.md
│   └── temp_excursion_sop.md
├── eval/
│   ├── run_eval.py        # Evaluation script
│   └── results.json       # Latest eval output
├── requirements.txt
└── README.md
```

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.11+ |
| [Ollama](https://ollama.com/) | Latest |

Ollama must be running locally on `http://localhost:11434` with the target model pulled:

```bash
ollama pull qwen2.5:7b
```

---

## Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd llm

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the API

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## API Reference

### `GET /health`
Returns server status.

```json
{ "status": "ok" }
```

---

### `POST /chat`
Plain chat with the LLM — no document retrieval.

**Request**
```json
{
  "message": "What is the standard customs delay procedure?",
  "model": "qwen2.5:7b",
  "temperature": 0.2
}
```

**Response**
```json
{
  "answer": "...",
  "model": "qwen2.5:7b",
  "latency_ms": 1420
}
```

---

### `POST /chat_structured`
RAG-powered endpoint. Retrieves top-3 relevant SOP documents and returns a grounded, structured answer.

**Request** — same shape as `/chat`

**Response**
```json
{
  "answer": "Notify the customs broker immediately and escalate to the logistics manager.",
  "confidence": 0.85,
  "citations": ["CUSTOMS_DELAY_SOP"],
  "follow_up_question": "Has the shipment been held for more than 48 hours?"
}
```

| Field | Description |
|---|---|
| `answer` | Grounded answer from SOP context |
| `confidence` | Model-estimated confidence (0.0 – 1.0) |
| `citations` | List of document IDs used |
| `follow_up_question` | Optional suggested next question |

---

## Adding SOP Documents

Drop any `.md` or `.txt` file into the `data/` folder. The RAG pipeline will automatically pick it up on the next request — no restart needed.

---

## Evaluation

Run the eval suite against the live API (make sure the server is running first):

```bash
python -m eval.run_eval
```

Results are saved to `eval/results.json`. The script checks:
- Whether each response has a valid, non-empty answer
- Whether confidence is within the `[0, 1]` range
- Whether citations is a valid list

---

## Configuration

| Parameter | Default | Description |
|---|---|---|
| `model` | `qwen2.5:7b` | Any model available in your Ollama instance |
| `temperature` | `0.2` | Generation temperature (0 = deterministic) |
| `OLLAMA_CHAT_URL` | `http://localhost:11434/api/chat` | Ollama endpoint (set in `ollama_client.py`) |

---

## Tech Stack

- **[FastAPI](https://fastapi.tiangolo.com/)** — REST API framework
- **[Uvicorn](https://www.uvicorn.org/)** — ASGI server
- **[Pydantic v2](https://docs.pydantic.dev/)** — Data validation & structured output
- **[Ollama](https://ollama.com/)** — Local LLM inference
- **[Requests](https://requests.readthedocs.io/)** — HTTP client for Ollama

---

## License

MIT
