# 🧠 Enterprise Knowledge Copilot

> **RAG + Agentic Workflow** — Production-ready AI assistant for internal enterprise Q&A

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org/)

---

## Overview

The Enterprise Knowledge Copilot answers internal employee queries by:

- 📄 **Retrieving** relevant documents from vector-indexed enterprise knowledge bases
- 🎫 **Searching** historical IT support tickets for past resolutions
- 📝 **Summarizing** retrieved context using LLM
- 📚 **Citing** all sources with document ID, page, and relevance score
- 🛡️ **Guardrails** — confidence scoring, hallucination detection, human escalation
- 💬 **Conversational** memory across multi-turn sessions

## Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│  Presentation Layer  │  React Chat UI (Vite, Glassmorphism Dark)    │
├──────────────────────┼──────────────────────────────────────────────┤
│  API Layer           │  FastAPI (POST /api/query, GET /api/health)  │
├──────────────────────┼──────────────────────────────────────────────┤
│  Agent Orchestration │  ReAct Agent → Document + Ticket + Summary   │
├──────────────────────┼──────────────────────────────────────────────┤
│  Tooling Layer       │  DocSearch │ TicketSearch │ Summarizer        │
├──────────────────────┼──────────────────────────────────────────────┤
│  Data Layer          │  ChromaDB (vectors) │ CSV (tickets)          │
├──────────────────────┼──────────────────────────────────────────────┤
│  Embedding Layer     │  SentenceTransformers (all-MiniLM-L6-v2)    │
├──────────────────────┼──────────────────────────────────────────────┤
│  LLM Layer           │  GPT-4o / Claude / Mock (configurable)      │
├──────────────────────┼──────────────────────────────────────────────┤
│  Guardrails Layer    │  Confidence │ Hallucination │ Escalation     │
└──────────────────────┴──────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- (Optional) Docker

### 1. Clone & Setup

```bash
cd Novus
cp .env.example .env            # Edit with your API keys (or keep MOCK_LLM=true)
pip install -r requirements.txt
```

### 2. Generate Sample Data

```bash
python scripts/generate_sample_data.py
```

Creates:
- `data/documents/*.md` — Kubernetes, Docker, FastAPI, Python, Kafka guides
- `data/tickets/it_tickets.csv` — 200 synthetic IT support tickets

### 3. Ingest Documents

```bash
python scripts/ingest_documents.py
```

Parses → Cleans → Chunks (750 chars, 100 overlap) → Embeds → Stores in ChromaDB.

### 4. Start Backend

```bash
uvicorn backend.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### 5. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### 6. (Optional) Docker

```bash
docker-compose up --build
```

Backend: http://localhost:8000 | Frontend: http://localhost:3000

## API Endpoints

| Method | Endpoint         | Description                              |
|--------|-----------------|------------------------------------------|
| POST   | `/api/query`    | Submit a knowledge query                 |
| GET    | `/api/health`   | Health check & system status             |
| POST   | `/api/feedback` | Submit feedback on a response (1-5 rating) |
| POST   | `/api/ingest`   | Trigger document ingestion pipeline      |

### Example Query

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-secret-key-change-in-production" \
  -d '{"query": "How do I restart a Kubernetes pod?", "session_id": "demo"}'
```

### Example Response

```json
{
  "query_id": "a1b2c3d4",
  "session_id": "demo",
  "answer": "To restart a Kubernetes pod, delete it and let the Deployment recreate it...",
  "citations": [
    {
      "chunk_id": "kubernetes_operations-p1-c3",
      "doc_id": "kubernetes_operations",
      "source": "data/documents/kubernetes_operations.md",
      "page": 1,
      "topic": "kubernetes",
      "relevance_score": 0.92,
      "snippet": "kubectl delete pod <pod-name> -n <namespace>..."
    }
  ],
  "confidence": 0.87,
  "escalation": { "escalate": false, "reason": "Response meets quality threshold." },
  "hallucination_detected": false
}
```

## Configuration

All settings via environment variables (see `.env.example`):

| Variable               | Default                    | Description                       |
|------------------------|----------------------------|-----------------------------------|
| `MOCK_LLM`            | `true`                     | Use mock LLM (no API key needed)  |
| `LLM_PROVIDER`        | `mock`                     | `openai` / `anthropic` / `mock`   |
| `OPENAI_API_KEY`      | —                          | OpenAI API key                    |
| `EMBEDDING_MODEL`     | `all-MiniLM-L6-v2`        | SentenceTransformers model        |
| `TOP_K`               | `5`                        | Number of chunks to retrieve      |
| `CONFIDENCE_THRESHOLD`| `0.65`                     | Below this → escalation triggered |
| `API_SECRET_KEY`      | `dev-secret-key-...`       | API authentication key            |

## Evaluation

```bash
python scripts/evaluate.py
```

Runs Precision@K, Recall@K, and MRR against 10 labeled test queries.

## Testing

```bash
pytest tests/ -v
```

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Pydantic settings
│   ├── auth.py              # API key auth
│   ├── api/                 # Routes + schemas
│   ├── agent/               # ReAct orchestrator + memory
│   ├── tools/               # Document search, ticket search, summarizer
│   ├── guardrails/          # Confidence, hallucination, escalation
│   ├── data/                # Ingestion, chunking, embeddings, vectorstore
│   └── evaluation/          # Precision@K, Recall@K, MRR
├── frontend/                # React (Vite) chat UI
├── scripts/                 # Data generation, ingestion, evaluation CLIs
├── kubernetes/              # K8s deployment manifests
├── tests/                   # pytest suite
├── Dockerfile               # Multi-stage build
└── docker-compose.yml       # Local orchestration
```

## Tech Stack

| Component     | Technology                        |
|--------------|-----------------------------------|
| Backend      | FastAPI + Uvicorn                 |
| Frontend     | React 18 + Vite                   |
| Agent        | Custom ReAct Orchestrator         |
| Vector DB    | ChromaDB (persistent)             |
| Embeddings   | SentenceTransformers              |
| LLM          | OpenAI / Anthropic / Mock         |
| PDF Parsing  | PyMuPDF                           |
| Tickets      | CSV + Pandas                      |
| Deployment   | Docker Compose + Kubernetes       |

## License

MIT
