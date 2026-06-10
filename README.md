# Retail Return AI

An AI-powered retail return authorization system built on **Oracle Database 23ai**, **GPT-3.5-turbo**, and **Oracle Vector Search**. It evaluates return requests in real time, explains decisions, detects fraud patterns, and answers natural-language questions about returns — all through a clean Streamlit dashboard.

---

## Features

| Feature | Description |
|---|---|
| **AI Decision Engine** | GPT-powered return authorization: APPROVE / DENY / REQUEST_INFO with risk scoring |
| **Oracle Vector Search** | Semantic policy retrieval using `VECTOR_DISTANCE(COSINE)` on `VECTOR(384)` embeddings |
| **RAG Pipeline** | 8-step retrieval-augmented generation — chunks, embeds, stores, searches, and answers |
| **AI Guru Chatbot** | Natural-language Q&A over return data — auto-detects return IDs and customer IDs from questions |
| **Risk Scoring** | Per-customer fraud risk (0–1) factored into every AI recommendation |
| **MCP Server** | FastMCP server exposes all tools to any MCP-compatible AI client |
| **REST API** | FastAPI backend with full CRUD for customers, returns, policies |
| **Analytics Dashboard** | Plotly charts for return trends, status breakdown, risk distribution |

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Database** | Oracle Database Free 23ai (Vector Search, JSON Duality Views, Identity Columns) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (384-dim vectors) |
| **AI / LLM** | OpenAI GPT-3.5-turbo |
| **Backend** | FastAPI + Uvicorn |
| **Frontend** | Streamlit + Plotly |
| **MCP** | FastMCP |
| **DB Driver** | `python-oracledb` (thin mode) |

---

## Project Structure

```
RetailReturnAI/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI routes
│   │   ├── models.py                  # Pydantic models
│   │   ├── services.py                # DB query layer
│   │   ├── rag_service.py             # RAG pipeline + AI Guru chatbot
│   │   ├── recommendation_service.py  # AI decision engine
│   │   ├── vector_service.py          # Embeddings + Oracle Vector Search
│   │   ├── openai_service.py          # OpenAI client
│   │   ├── db.py                      # Oracle connection helpers
│   │   └── config.py                  # Env config
│   └── mcp/
│       └── server.py                  # FastMCP tool server
├── database/
│   ├── 01_tables.sql                  # Schema
│   ├── 02_sample_data.sql             # 10 customers, 15 products, 20 returns
│   ├── 03_indexes_vectors.sql         # Vector indexes
│   └── 04_duality_views.sql           # JSON Relational Duality Views
├── frontend/
│   └── streamlit_app.py               # Streamlit dashboard
├── setup.py                           # One-shot DB setup + embedding loader
├── requirements.txt
└── .env                               # Secrets (not committed)
```

---

## Getting Started

### Prerequisites

- Oracle Database Free 23ai (local or Docker)
- Python 3.11+
- OpenAI API key

### 1. Clone and install

```bash
git clone https://github.com/adityajagtap18/RetailReturnAI.git
cd RetailReturnAI
pip install -r requirements.txt
```

### 2. Configure environment

Create a `.env` file in the project root:

```env
ORACLE_USER=your_oracle_user
ORACLE_PASSWORD=your_oracle_password
ORACLE_DSN=localhost/FREEPDB1
OPENAI_API_KEY=sk-...
```

### 3. Run database setup

```bash
python setup.py
```

Creates all tables, loads 10 customers / 15 products / 20 sample returns, and stores policy embeddings into Oracle Vector Search.

### 4. Start the API

```bash
uvicorn backend.app.main:app --reload
```

API runs at `http://localhost:8000` — Swagger docs at `http://localhost:8000/docs`.

### 5. Start the dashboard

```bash
streamlit run frontend/streamlit_app.py
```

Dashboard runs at `http://localhost:8501`.

---

## Dashboard Pages

**Dashboard** — Live stats: total returns, approval rate, average risk score, recent activity.

**Customer Details** — Look up any customer by ID. View loyalty tier, risk score gauge, and full return history.

**Submit Return** — Submit a new return request: customer, product, reason, item condition.

**AI Decision** — Run the AI recommendation engine on any pending return. Returns APPROVE / DENY / REQUEST_INFO with risk score, confidence, explanation, and next actions.

**AI Guru Chat** — Ask natural-language questions:
- *Why was return #3 denied?*
- *What is the risk level for customer 4?*
- *Has customer 6 had suspicious return patterns?*
- *What policy applies to electronics returns?*

Auto-detects return or customer IDs from your question, fetches live DB data, and augments with Oracle Vector Search results.

**Analytics** — Return status breakdown, top reasons, risk histogram, volume over time.

---

## RAG Pipeline

```
User Question
   │
   ├── Extract return_id / customer_id from question text (regex)
   ├── Fetch full record from Oracle DB
   │     (customer + product + reason + status + AI explanation)
   ├── Store context as VECTOR(384) chunks → return_chunks table
   ├── Oracle Vector Search
   │     SELECT ... VECTOR_DISTANCE(embedding, :query_vec, COSINE)
   │     FETCH FIRST 3 ROWS ONLY
   ├── Build augmented prompt (DB context + top-k policy chunks)
   └── GPT-3.5-turbo → Final Answer
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/customer/{id}` | Get customer profile |
| GET | `/customer/{id}/history` | Get return history for a customer |
| GET | `/returns` | List all returns |
| GET | `/returns/{id}` | Get a single return |
| POST | `/returns` | Submit a new return request |
| POST | `/recommendation/{id}` | Run AI decision on a return |
| POST | `/chat` | AI Guru chatbot |
| POST | `/search` | Oracle Vector Search |
| GET | `/policies` | Get return policies by category |
| GET | `/stats` | Dashboard statistics |

---

## MCP Server

Exposes all tools to MCP-compatible AI clients (e.g. Claude Desktop):

```bash
python -m backend.mcp.server
```

Tools: `get_customer`, `get_return_request`, `get_customer_history`, `generate_ai_recommendation`, `ask_guru`, `search_similar_returns`, `get_policy_rules`.

---

## Sample Data

| Entity | Count |
|--------|-------|
| Customers | 10 (BRONZE → PLATINUM loyalty tiers, varied risk scores) |
| Products | 15 (Electronics, Clothing, Home, Sports) |
| Return Requests | 20 (APPROVED, DENIED, PENDING, REQUEST_INFO) |
| Return Policies | 5 (category-specific + general merchandise) |
| Return Reasons | 8 (DEFECTIVE, WRONG_ITEM, CHANGED_MIND, etc.) |

---

## Author

**Aditya Jagtap** — [github.com/adityajagtap18](https://github.com/adityajagtap18)
