# Novus: Enterprise Knowledge Copilot - Implementation Plan

## 1. Solution Architecture Overview
Novus is a modular RAG (Retrieval-Augmented Generation) system designed for enterprise IT support and knowledge retrieval. It utilizes an agentic orchestration layer to handle complex queries, grounded by multi-source retrieval and robust guardrails.

### High-Level Component Diagram
```mermaid
graph TD
    User((User)) <--> Frontend[React Vite Frontend]
    Frontend <--> API[FastAPI Backend]
    
    subgraph "Orchestration Layer"
        API --> Orchestrator[Agent Orchestrator]
        Orchestrator --> Planner[Reasoning/Planning Engine]
        Orchestrator --> Guardrails[Guardrails & Safety]
    end
    
    subgraph "Retrieval Engine"
        Orchestrator --> DocSearch[Vector Document Search]
        Orchestrator --> TicketSearch[IT Ticket Engine]
        DocSearch --> VectorDB[(ChromaDB / Qdrant)]
        TicketSearch --> FileDB[(Tickets CSV)]
    end
    
    subgraph "External AI Services"
        Orchestrator --> LLM[Groq / OpenAI / Ollama]
        DocSearch --> Embeddings[SentenceTransformers]
    end
```

---

## 2. Low-Level Design (LLD)

### Backend Modules
- **`backend/main.py`**: Entry point, FastAPI initialization, and CORS configuration.
- **`backend/agent/orchestrator.py`**: The "brain" of the system. Implements `AgentOrchestrator` which manages the lifecycle of a query.
- **`backend/api/routes.py`**: Defines REST endpoints (`/query`, `/ingest`, `/feedback`, `/upload`).
- **`backend/data/vectorstore.py`**: Interface for vector operations, supporting both local (Chroma) and cloud (Qdrant) targets.
- **`backend/guardrails/`**: Contains logic for hallucination detection (`hallucination.py`) and human escalation (`escalation.py`).

### Key Classes
- `AgentOrchestrator`: Handles parallel retrieval, reranking, and synthesis.
- `TicketSearchEngine`: In-memory keyword and relevance scoring for historical IT tickets.
- `EmbeddingService`: Singleton for generating text embeddings using `all-MiniLM-L6-v2`.

---

## 3. Data Engineering & Sources

### Data Sources
1.  **Internal Documentation**: PDFs, Markdown, and TXT files containing SOPs, network diagrams, and HR policies.
2.  **IT Support Tickets**: Historical `it_tickets.csv` and `tickets_advanced.csv` containing past resolutions.
3.  **User Feedback**: Captured via `/api/feedback` and stored in `feedback_log.csv` for system refinement.

### Ingestion Pipeline
1.  **Parsing**: `PyMuPDF` for PDFs; regex-based sectioning for Markdown.
2.  **Cleaning**: Normalization of whitespace, removal of control characters, and metadata extraction.
3.  **Chunking**: Recursive character splitting (Target: 750 tokens, 100 overlap).
4.  **Embedding**: Generation of 384-dimensional vectors.
5.  **Storage**: Persistence in ChromaDB with metadata (doc_id, source, page, topic).

---

## 4. Data Model

### Entity Relationship Diagram (Conceptual)
```mermaid
erDiagram
    DOCUMENT ||--o{ CHUNK : contains
    CHUNK ||--|| VECTOR : has
    TICKET ||--o{ RESOLUTION : provides
    QUERY ||--o{ CITATION : generates
    QUERY ||--|| FEEDBACK : receives
    
    CHUNK {
        string chunk_id
        string doc_id
        string content
        int page
        string topic
    }
    TICKET {
        string ticket_id
        string issue_summary
        string resolution
        string category
    }
```

---

## 5. Data Flow Diagram (DFD)

### Query Processing Flow
```mermaid
flowchart LR
    A[User Query] --> B(API Layer)
    B --> C{Agent Planner}
    C -->|Internal Docs| D[Vector Search]
    C -->|Past Issues| E[Ticket Search]
    D --> F[Reranker]
    E --> G[Context Assembly]
    F --> G
    G --> H[LLM Synthesis]
    H --> I[Guardrails Check]
    I -->|Passed| J[Final Answer + Citations]
    I -->|Failed| K[Human Escalation]
```

---

## 6. Sequence Diagram

### Query Execution Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend (FastAPI)
    participant A as Orchestrator
    participant V as Vector Store
    participant L as LLM (Groq)

    U->>F: Types "How to reset VPN?"
    F->>B: POST /api/query
    B->>A: run(query)
    A->>A: Plan: Needs Docs & Tickets
    par Retrieval
        A->>V: Search chunks
        V-->>A: [Chunk 1, Chunk 2]
        A->>A: Search CSV Tickets
    end
    A->>L: Generate Answer (Context + Query)
    L-->>A: "Go to settings... [KB-1]"
    A->>A: Validate Citations & Confidence
    A-->>B: QueryResponse
    B-->>F: Render UI Components
    F-->>U: Display Answer + Escalation Button
```

---

## 7. State Transition Diagram

### Agent Decision States
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Planning: Receive Query
    Planning --> Retrieving: Search Required
    Planning --> Synthesizing: General Knowledge
    Retrieving --> Reranking: Chunks Found
    Retrieving --> Synthesizing: No Context
    Reranking --> Synthesizing
    Synthesizing --> Guardrails: Response Generated
    Guardrails --> Success: Confidence > 0.65
    Guardrails --> Escalation: Low Confidence / Hallucination
    Success --> Idle
    Escalation --> Idle
```

---

## 8. Open-Source Tools & Libraries

| Category | Tool / Library | Purpose |
| :--- | :--- | :--- |
| **Framework** | FastAPI | High-performance API layer |
| **Vector DB** | ChromaDB | Local vector embeddings storage |
| **LLM Orchestration** | LangChain / Custom | Agentic flow management |
| **Embeddings** | SentenceTransformers | Text to vector conversion |
| **Frontend** | React + Vite | UI/UX implementation |
| **Styling** | Vanilla CSS + Framer Motion | Premium aesthetic and animations |
| **PDF Processing** | PyMuPDF (fitz) | Document parsing |
| **Data Handling** | Pandas | CSV ticket processing |

---

## 9. Deployment Strategy
- **Containerization**: Docker and Docker-Compose for multi-service setup (Frontend, Backend, Ollama).
- **Environment**: Pydantic-based configuration management via `.env` files.
- **Scalability**: Qdrant integration for production-grade vector search.
