# SchemeSaarthi (AGSIS)
### *Plain-Language Scheme Discovery & Application Readiness Assistant*

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-teal.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange.svg)](https://langchain-ai.github.io/langgraph/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG-purple.svg)](https://www.trychroma.com/)
[![React](https://img.shields.io/badge/React-18-cyan.svg)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-blue.svg)](https://www.typescriptlang.org)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38bdf8.svg)](https://tailwindcss.com)

**SchemeSaarthi** is a full-stack Agentic AI platform that helps Indian citizens discover government welfare schemes, check indicative eligibility, prepare required documents, and follow step-by-step application roadmaps in **English, Hindi (`हिंदी`), and Marathi (`मराठी`)**.

It coordinates **six specialized AI agents** over **LangGraph**, combines **ChromaDB RAG** (with autonomous external `.gov.in` / `.nic.in` website & link extraction) with **deterministic eligibility rules**, provides **OCR-assisted document readiness**, and enforces source authenticity through an official-domain verification gatekeeper.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    Citizen([👤 Citizen / Web User]) --> Frontend[React 18 + Vite + TypeScript + Tailwind CSS]
    Frontend <-->|REST API + JWT| Backend[FastAPI Async REST API]
    
    subgraph MultiAgent [LangGraph Stateful Multi-Agent Engine]
        A1[1. Citizen Profiling Agent] -->|Profile Complete| A2[2. Scheme Discovery Agent]
        A1 -.->|Missing Required Fields| F1[Targeted Follow-up Prompt]
        F1 -.-> A1
        A2 -->|Candidate Schemes| A3[3. Eligibility Assessment Agent]
        A3 -->|Deterministic Checks| A4[4. Document Intelligence Agent]
        A4 -->|Checklist & Optional OCR| A5[5. Application Guidance Agent]
        A5 -->|Roadmap & Deadlines| A6[6. Verification Agent - Quality Gate]
        A6 -->|Verified with Warnings / Approved| Results([📊 Indicative Guidance Dashboard])
    end

    Backend --> MultiAgent
    A2 <--> VectorDB[(ChromaDB Embeddings)]
    A3 <--> Rules[(Deterministic Rule Engine)]
    A4 <--> OCR[PyMuPDF & Tesseract OCR]
    A6 <--> SourceGov[(Official Domain Registry *.gov.in)]
    Backend <--> DB[(PostgreSQL / SQLite via SQLAlchemy)]
```

---

## 🤖 The Six Specialized AI Agents

Unlike chatbots that bundle all instructions into a single fuzzy prompt, AGSIS employs discrete agents running on LangGraph state transitions:

1. **Citizen Profiling Agent (`app/agents/citizen_profiling.py`)**:
   - Collects citizen inputs under informed consent.
   - Normalizes state, district, age, income bands, caste categories, and educational levels.
   - Detects contradictions (e.g., student aged 75 or BPL with ₹10,00,000 income).
   - Generates targeted follow-up questions without silently guessing missing data.

2. **Scheme Discovery Agent (`app/agents/scheme_discovery.py`)**:
   - Executes hybrid retrieval combining ChromaDB vector similarity search with structured metadata filters (jurisdiction, state, occupation).
   - Retrieves grounded records across central and state welfare catalogues.

3. **Eligibility Assessment Agent (`app/agents/eligibility_assessment.py`)**:
   - **Deterministic Python Evaluation**: Exact thresholds (income limits, age bands, qualification ranks) are validated strictly in code to eliminate arithmetic hallucination.
   - Assigns condition-by-condition statuses: `SATISFIED`, `NOT_SATISFIED`, `UNKNOWN`, `NEEDS_INTERPRETATION`.
   - Missing fields are explicitly categorized as `UNKNOWN`.

4. **Document Intelligence Agent (`app/agents/document_intelligence.py`)**:
   - Maps candidate schemes to required and optional document checklists.
   - Coordinates optional client uploads, extracting text via **PyMuPDF** and **Tesseract OCR**.
   - Estimates extraction confidence and displays fields for citizen verification.
   - Enforces immediate document deletion according to privacy retention policies.

5. **Application Guidance Agent (`app/agents/application_guidance.py`)**:
   - Translates official circulars into sequential preparation steps.
   - Highlights in-person department or Tehsil visits.
   - Attaches verified official portal links (`scholarships.gov.in`, `pmkisan.gov.in`, `mpedistrict.gov.in`).

6. **Verification Agent (`app/agents/verification.py`)**:
   - Serves as the quality-control gatekeeper.
   - Checks every claim against an approved government domain allowlist (`*.gov.in`, `*.nic.in`).
   - Flags stale records older than 180 days.
   - Restricts unverified benefit amounts and unsupported application deadlines.

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.11+ or 3.12+
- Node.js 18+ & npm 9+
- (Optional) Tesseract OCR for physical document scanning

### 1. Clone & Set Environment
```bash
git clone https://github.com/your-team/AGSIS.git
cd AGSIS
cp .env.example .env
```

### 2. Backend Setup
```bash
# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Run database & knowledge base initialization
python scripts/init_knowledge_base.py

# Launch FastAPI backend
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be live at: **http://localhost:8000/api/docs**

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Web Application will be live at: **http://localhost:5173**

---

## 🐳 Docker Deployment

Run the complete multi-container stack (PostgreSQL + FastAPI + React + Nginx):
```bash
docker-compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- Swagger Docs: `http://localhost:8000/api/docs`

---

## 🏆 Evaluator & Judge Walkthrough (Demo Mode)

SchemeSaarthi provides one-click **Citizen Demo** and **Admin Demo** sessions so evaluators can explore the complete system without creating an account:

1. Open **http://localhost:5173**.
2. Choose **Citizen Demo** or **Admin Demo** from the top navigation bar, home screen, or `/login` portal:
   - **Citizen Demo**: Loads a seeded Maharashtra student profile (`Pune, Maharashtra`, Undergraduate, ₹1,50,000/yr) and opens the Citizen Dashboard:
     - **Profile Wizard & 6-Agent AI Assessment**: Run the LangGraph pipeline and inspect condition-by-condition deterministic eligibility (`SATISFIED`, `NOT_SATISFIED`, `UNKNOWN`, `NEEDS_INTERPRETATION`), document checklists, application roadmaps, and official-domain verification.
     - **Documents & OCR**: Upload `PDF`, `JPG`, `JPEG`, or `PNG` files for PyMuPDF/Tesseract OCR extraction, confidence scoring, and citizen confirmation.
     - **Autonomous Multilingual AI Assistant**: Ask scheme questions in **English, Hindi, or Marathi** — the assistant autonomously queries ChromaDB RAG, evaluates eligibility, and returns official portal citations.
   - **Admin Demo**: Opens the Admin Dashboard featuring:
     - **Real-Time Usage & Actions**: Live 5-second auto-refreshing analytics, registered users with stored profile data, top actions breakdown, and real-time activity feed.
     - **Knowledge Base & RAG**: Autonomously fetch external `.gov.in` / `.nic.in` websites and linked guidelines, extract structured scheme info into the database, sync official sources, and test metadata-filtered RAG queries.

---

## 🛡️ Responsible AI & Privacy Safeguards

- **No Official Endorsement Claims**: AGSIS clearly presents itself as an indicative guidance tool. Final benefit decisions always rest with the responsible government department.
- **No Hallucinated Deadlines or Benefits**: Deadlines and amounts are marked unverified unless supported by published gazette notifications.
- **Privacy by Design**: No Aadhaar numbers, PAN numbers or bank account details are permanently collected or stored.
- **Ephemeral OCR Pipeline**: Uploaded documents are processed in volatile memory or temporary directories and purged immediately after extraction.

---

## 📂 Project Structure

```
AGSIS/
├── backend/
│   ├── app/
│   │   ├── agents/          # 6 LangGraph specialized agents
│   │   ├── api/             # FastAPI routers (auth, profile, schemes, workflow, ocr, admin)
│   │   ├── core/            # Configuration, JWT security, logging
│   │   ├── database/        # Async SQLAlchemy session management
│   │   ├── graph/           # LangGraph workflow, state schema, and routing edges
│   │   ├── models/          # Normalized SQLAlchemy database models
│   │   ├── ocr/             # PyMuPDF and Tesseract extraction pipeline
│   │   ├── rag/             # ChromaDB vector embedding & ingestion pipeline
│   │   ├── schemas/         # Pydantic v2 schemas
│   │   ├── services/        # Seed scheme database & business logic
│   │   └── main.py          # FastAPI application entry point
│   ├── tests/               # Pytest automated test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable UI components & Navbar
│   │   ├── context/         # Auth & Multilingual translation contexts
│   │   ├── pages/           # Landing, Dashboard, Profile Wizard, Schemes, Assistant, Demo
│   │   ├── services/        # Axios API client
│   │   └── index.css        # Tailwind design system
│   ├── Dockerfile
│   └── package.json
├── scripts/                 # Knowledge base initialization & run scripts
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🧪 Running Automated Tests

Run the complete backend test suite:
```bash
cd backend
pytest tests/test_all.py -v
```

---

## 📚 Additional Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [REST API Reference](docs/API.md)
- [Technical Audit & Testing Report](docs/TESTING_REPORT.md)

---

*SchemeSaarthi — Plain-Language Scheme Discovery & Application Readiness Assistant.*
