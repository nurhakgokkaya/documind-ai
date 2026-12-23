<div align="center">

# DocuMind AI

**AI-Powered Document & Lecture Notes Assistant (Hybrid RAG with Source Citations)**

[![CI](https://github.com/nurhakgokkaya/documind-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/nurhakgokkaya/documind-ai/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![React](https://img.shields.io/badge/React_19-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_4-8E75B2?logo=googlegemini&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-0F766E)

</div>

---

## Overview

**DocuMind AI** is a full-stack **Retrieval-Augmented Generation (RAG)** study and knowledge workbench built to turn PDFs, Markdown files, and lecture notes into a queryable, citation-backed workspace. Every answer cites its exact source passage with inline `[1]` badges so users can audit claims directly in the interactive **Source Inspector** instead of trusting ungrounded model output.

It works **out of the box** without an API key using grounded **BM25 Extractive Citation Mode**, and upgrades seamlessly to **Hybrid Search (`gemini-embedding-001` + BM25)** and **Gemini 4 Hydrogen (`gemini-4-hydrogen`)** via the modern `google-genai` Interactions API when a key is provided via `.env` or the browser session Settings modal.

<details>
<summary>🇹🇷 <b>Türkçe Özet</b> (Görüntülemek için tıklayın)</summary>

<br/>

**DocuMind AI**, PDF, Markdown ve ders notlarınızı yükleyip kaynak atıflı soru-cevap yapabileceğiniz uçtan uca bir **RAG (Retrieval-Augmented Generation)** uygulamasıdır.

- **Hibrit Arama (BM25 + Vektör):** Türkçe karakter uyumlu BM25 kelime eşleşmesi ile `gemini-embedding-001` vektör kosinüs benzerliğini birleştirir.
- **İki Çalışma Modu:** API anahtarı olmadan bile **Çıkarımsal Atıf Modu** ile çalışır; `.env` veya arayüzdeki Ayarlar penceresinden isteğe bağlı Gemini API anahtarı eklendiğinde **`gemini-4-hydrogen` (Interactions API)** ile sentezlenmiş ve atıflı yanıtlar üretir.
- **Etkileşimli Kaynak İnceleyici:** Yanıtlardaki `[1]`, `[2]` etiketlerine tıklandığında ilgili sayfa, eşleşme skoru ve tam pasaj sağ panelde açılır.
- **Teknolojiler:** Python 3.12, FastAPI, SQLAlchemy 2.0, PostgreSQL 16 (yerelde sıfır kurulum SQLite desteği), React 19, TypeScript, Vite, Docker Compose ve GitHub Actions CI.

</details>

---

## Architecture

```mermaid
flowchart LR
    U["Browser (React 19 + TypeScript)"] -->|"/api/* (REST)"| API["FastAPI Backend"]
    API --> ING["Document Extractor & Chunker (pypdf + TR/EN Tokenizer)"]
    API --> RAG["Hybrid RAG Engine (BM25 + Cosine Similarity)"]
    RAG -->|"Optional Key"| GEM["Gemini 4 Hydrogen (Interactions API) & gemini-embedding-001"]
    ING --> DB[("PostgreSQL 16 (SQLAlchemy 2.0)")]
    RAG --> DB
    API --> DB
```

---

## Key Features

- **Document Ingestion:** Drag-and-drop `.pdf`, `.md`, and `.txt` uploads (up to 10 MB), raw Markdown note pasting, and 1-click English & Turkish sample lecture notes.
- **Turkish & English Aware Chunking:** Overlapping semantic chunking preserving page numbers and Turkish Unicode casing (`İ`/`i`, `I`/`ı`).
- **Hybrid Retrieval & Grounded Answers:** Combines Okapi BM25 lexical matching with `gemini-embedding-001` vector similarity (`0.7 * cosine + 0.3 * bm25`) and generates source-cited responses with `gemini-4-hydrogen` (or grounded extractive bullets with zero configuration).
- **Interactive Source Inspector:** Click inline `[1]` citation chips or source pills to verify the exact full chunk text, page number, match score bar, and surrounding document passages.
- **Study Notebooks & Scope Filtering:** Organize notes into color-coded notebooks, filter Q&A to specific documents via checkboxes, and trigger one-click study prompts (*Summarize*, *5 Exam Questions*, *Key Concepts*).
- **Bilingual UI (TR / EN):** Switch between Turkish and English instantly from the top header.
- **Clean Persistence:** Full PostgreSQL 16 schema (`backend/sql/schema.sql`) via SQLAlchemy 2.0, plus automatic SQLite fallback for frictionless local runs and tests.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health, database backend, and active model info |
| `GET` | `/api/samples` | List built-in sample lecture notes |
| `GET / POST` | `/api/notebooks` | List or create study notebooks |
| `PATCH / DELETE` | `/api/notebooks/{id}` | Update or delete a notebook |
| `GET` | `/api/documents` | List documents (optionally filtered by `notebook_id`) |
| `POST` | `/api/documents/upload` | Upload & index a `.pdf`, `.md`, or `.txt` file |
| `POST` | `/api/documents/text` | Ingest a pasted Markdown/plain-text note |
| `POST` | `/api/documents/sample` | Import a built-in English or Turkish sample note |
| `GET` | `/api/documents/{id}/chunks` | Fetch all indexed chunks for a document |
| `DELETE` | `/api/documents/{id}` | Delete a document and cascade-delete its chunks |
| `GET` | `/api/chunks/{id}` | Retrieve a single chunk for citation inspection |
| `POST` | `/api/ask` | Run hybrid retrieval + grounded Q&A and persist messages |
| `GET / DELETE` | `/api/messages` | List or clear chat history |

---

## Quick Start

### Option 1: Windows Standalone (`.exe`) — Zero Setup

Download the latest **`DocuMindAI.exe`** from [GitHub Releases](https://github.com/nurhakgokkaya/documind-ai/releases/latest) and double-click to launch — no Python, Node.js, or Docker required. It starts a local server and opens automatically in your browser.

### Option 2: Docker Compose (PostgreSQL 16 + FastAPI + React/Nginx)

```bash
cp .env.example .env
# Optional: set GEMINI_API_KEY in .env for Gemini 4 generative answers & embeddings
docker compose up --build
```

Open **http://localhost:3000** (API docs available at **http://localhost:8000/docs**).

### Option 3: Local Development (Zero-Setup SQLite Fallback)

**Backend:**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend (separate terminal):**
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

---

## Testing & Verification

```bash
# Backend unit & API integration tests
cd backend && PYTHONPATH=. pytest -v

# Frontend TypeScript check & production build
cd frontend && npm run build
```

Both suites run automatically on every push and pull request via [GitHub Actions](.github/workflows/ci.yml).

---

## Project Structure

```text
documind-ai/
├── .github/workflows/ci.yml   # Automated backend pytest & frontend build CI
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI routes & optional SPA hosting
│   │   ├── config.py          # Environment settings (PostgreSQL / SQLite / Gemini)
│   │   ├── database.py        # SQLAlchemy 2.0 engine & session factory
│   │   ├── models.py          # Notebook, Document, Chunk, Message ORM models
│   │   ├── schemas.py         # Pydantic v2 request/response contracts
│   │   └── services/
│   │       ├── chunker.py     # pypdf extraction, TR/EN tokenizer, overlapping chunker
│   │       ├── rag.py         # Okapi BM25, cosine hybrid scoring, extractive fallback
│   │       ├── gemini.py      # google-genai Interactions API & embeddings wrapper
│   │       └── samples.py     # Curated EN/TR lecture note fixtures
│   ├── sql/schema.sql         # Standalone PostgreSQL DDL reference
│   ├── tests/                 # Unit & API integration test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # Sidebar, ChatPanel, SourceInspector, Modals
│   │   ├── lib/               # Typed API client & TR/EN i18n dictionary
│   │   ├── styles/index.css   # Editorial Vanilla CSS design system
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── types.ts
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── docker-compose.yml
├── .env.example
├── LICENSE
└── README.md
```

---

## License

Licensed under the [MIT License](LICENSE) — created by [Nurhak Gökkaya](https://github.com/nurhakgokkaya).
