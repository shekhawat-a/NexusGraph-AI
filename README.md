# NexusGraph — Financial Cybercrime Investigation Backend

**FastAPI + NetworkX graph analytics that turns FIRs, bank logs, and call records into an investigation graph — then ranks suspects, detects mule accounts, and generates a priority freeze list.**

![Tests](https://img.shields.io/badge/tests-19%20passing-brightgreen) ![CI](https://github.com/shekhawat-a/NexusGraph-AI/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.12-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688)

> All bundled data is **synthetic** (fictional FIRs, bank logs, and CDRs generated for hackathon demonstration). No real case data is included.

## What it does

Investigators drown in disconnected evidence: a Hindi/English FIR here, bank transaction logs there, call records somewhere else. NexusGraph fuses them into one directed graph of people, phones, companies, bank accounts, and crypto wallets — and answers the three questions that matter first:

- **Who is running this?** — suspects ranked by composite network centrality (PageRank + degree)
- **Which accounts are mules?** — high fan-in/fan-out accounts that pass funds straight through
- **What do we freeze first?** — bank accounts priority-sorted by transaction throughput, mules boosted

## Architecture

```
FIR / PDF / image / CSV upload
        │
        ▼
┌──────────────────┐   Groq LLM extraction + rule-based fallback parser
│  Ingestion & AI  │   OCR (Tesseract / Groq vision) for scanned documents
│  extraction      │   Multi-crime entity parsing, cross-report linking
└────────┬─────────┘
         ▼
┌──────────────────┐   NetworkX DiGraph: typed nodes (Person, Phone, Company,
│  Graph engine    │   BankAccount, CryptoWallet), relation-labelled edges
└────────┬─────────┘
         ▼
┌──────────────────┐   Mule detection · suspect ranking · freeze list
│  Analytics API   │   OSINT scan endpoint (TinyFish web agent)
└──────────────────┘
```

## API

| Endpoint | Description |
|---|---|
| `GET /health` | Service health |
| `POST /api/upload/` | Upload FIR (text/PDF/image) or bank-log CSV → extracted entities + entity graph |
| `GET /api/graph/` | Full investigation graph in `{nodes, edges}` format |
| `GET /api/graph/mules` | Detected mule accounts (fan-in/fan-out + pass-through ratio) |
| `GET /api/graph/suspects` | Ranked suspects by network centrality |
| `GET /api/graph/freeze-list` | Priority-sorted account freeze list |
| `POST /api/osint/scan` | OSINT lookup for a phone number / shell company (TinyFish agent) |

Interactive docs at `/docs` once running.

## Tech stack

Python 3.12 · FastAPI · NetworkX · pandas · Groq LLM API (entity extraction + vision OCR) · PyMuPDF · Tesseract OCR · Pytest · GitHub Actions CI

## Setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY (and TINYFISH_API_KEY for OSINT)
uvicorn main:app --reload --port 8000
```

Without API keys the service still runs: entity extraction falls back to the built-in rule-based parser, and graph analytics work on the bundled synthetic demo data.

## Tests

19 offline tests (external APIs mocked — no keys or network needed):

```bash
cd backend && python -m pytest tests -q
```

Coverage includes the upload pipeline (text/PDF/image/CSV, OCR fallbacks, content-type validation), graph analytics (mule detection, freeze-list ordering, suspect ranking), and API surface (health, CORS policy, clean OSINT failure without keys).

## My role

Built with a hackathon team at Build for Bharat 2.0. I owned the **OSINT integration** (TinyFish web-agent scan endpoint) and backend integration; teammates contributed the AI extraction engine and graph analytics modules. I maintain the repository and its security/CI hardening.

## Roadmap

- Persist the graph (Neo4j) instead of in-memory NetworkX for multi-case investigations
- Auth + role-based access for investigator teams
- Streaming ingestion for live bank-log feeds
