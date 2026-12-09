# 🤖 InsightX AI Data Analyst Agent

An AI-powered data analysis assistant that turns raw CSV/Excel files into instant insights — ask questions in plain English, generate visualizations, run SQL queries, and export executive-ready reports, all in one secure app.

[![CI](https://github.com/Mehul-Vishwakarma/insightx-ai-data-analyst-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/Mehul-Vishwakarma/insightx-ai-data-analyst-agent/actions/workflows/ci.yml)

> Run it locally (see Setup below) and upload `data/sample_sales.csv` to try every feature instantly — no file hunting needed.

---

## 🚀 Features (4 Core Modules)

| Module | Description | Security |
|--------|-------------|----------|
| **🤖 Ask AI** | Natural language Q&A with chat history via LangChain agent | ✅ Sandboxed code execution |
| **📊 Visualizations** | Interactive charts auto-matched to column types (Plotly) | ✅ Local-only, no data export |
| **💻 SQL Lab** | Read-only SQL queries on your data via DuckDB | ✅ Injection-blocked, read-only |
| **📑 AI Reports** | Executive reports with business recommendations | ✅ Prompt sanitized |

---

## 🔒 Security

InsightX is built with security as a priority:

- **`allow_dangerous_code=False`** — The LangChain pandas agent runs in a restricted mode. Arbitrary Python code execution is **disabled**.
- **SQL Injection Protection** — Only `SELECT` and `WITH` queries are allowed. Dangerous keywords (`DROP`, `DELETE`, `INSERT`, `UPDATE`, `ALTER`, `CREATE`, etc.) are blocked. Multiple statements are rejected.
- **Error Sanitization** — Error messages are stripped of file paths, API keys, and system details before being shown to users.
- **Connection Management** — All database connections use context managers to ensure cleanup.
- **API Key Validation** — API keys are validated by format (`AIza` prefix for Gemini) and are **never stored in session state in plaintext** — only a masked value and a hash are kept.
- **Prompt-Injection Detection** — Questions matching known injection patterns are rejected before reaching the LLM.
- **Rate Limiting** — AI requests are capped per session, and uploaded file size/type is validated.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| LLM | Google Gemini (`GEMINI_MODEL` env var, default `gemini-1.5-flash`) |
| Agent Framework | LangChain + LangChain Experimental |
| Data Processing | Pandas, DuckDB |
| Visualization | Plotly |
| Frontend / Deployment | Streamlit |
| Environment Management | python-dotenv |

---

## 📸 Demo Walkthrough

### 1. Dataset Dashboard
Upload any CSV/Excel and instantly see key dataset metrics — rows, columns, missing values, duplicates, and memory usage.

![Dataset dashboard](docs/screenshots/s_main.png)

### 2. Ask Natural Language Questions
Ask questions like *"Which studio has the highest average revenue?"* — the agent autonomously writes and executes pandas code to find the answer. Full chat history is preserved in the session.

![Ask AI](docs/screenshots/s_qa.png)

### 3. Dataset Info Tab
Full column-level profiling — data types, missing %, unique value counts, and sample values at a glance.

### 4. Smart Visualizations
Pick any column — numeric columns show Histogram/Box Plot/Line options, categorical columns show Bar Chart/Pie Chart.

![Visualizations](docs/screenshots/s_viz.png)

### 5. SQL Query Engine
Run standard SQL on your uploaded dataset with DuckDB. Invalid or dangerous queries are rejected with a clean error message.

![SQL Lab](docs/screenshots/s_sqlquery.png)

### 6. Executive Report
One click generates a full executive summary with 7 sections including business recommendations. Download as Markdown or TXT.

![Executive report](docs/screenshots/s_summary.png)

---

## ⚙️ Setup & Installation

```bash
# Clone the repository
git clone https://github.com/Mehul-Vishwakarma/insightx-ai-data-analyst-agent.git
cd insightx-ai-data-analyst-agent

# Install dependencies
pip install -r requirements.txt

# Add your Gemini API key (copy the example file, then edit it)
cp .env.example .env
#   Windows (PowerShell):  Copy-Item .env.example .env

# Run the app  (Windows shortcut: just double-click run.bat)
streamlit run app.py
```

Then open http://localhost:8501 and upload **`data/sample_sales.csv`** (bundled for this purpose), or any CSV/XLSX up to 50 MB.

### Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` (or `GEMINI_API_KEY`) | For AI features | Your Gemini API key from [aistudio.google.com](https://aistudio.google.com) |
| `GEMINI_MODEL` | No | Override the model (default: `gemini-1.5-flash`) |

> **Note:** `protobuf==5.29.6` is pinned in `requirements.txt`. This version is verified working with Streamlit and `langchain-google-genai`. Protobuf 6.x/7.x may cause `is_repeated` attribute errors. Do not upgrade protobuf.

Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com).

---

## 📂 Project Structure

```
├── app.py               # Main Streamlit application
├── utils.py             # Pure security helpers (SQL validation, key masking, ...)
├── requirements.txt     # Python dependencies (pinned)
├── run.bat              # Windows one-click launcher
├── .env.example         # Copy to .env and add your Gemini key
├── .streamlit/config.toml
├── data/
│   └── sample_sales.csv # Demo dataset — upload this to get started
├── tests/
│   └── test_utils.py    # Unit tests for utils.py (stdlib unittest)
└── docs/
    ├── DIAGRAMS.md      # Architecture diagrams (Mermaid) — see docs/diagrams/
    ├── diagrams/        # Diagram sources (.mmd) + rendered .png
    ├── screenshots/     # UI screenshots used in this README
    ├── architecture/    # System architecture diagram
    └── report/          # Project report (Markdown + DOCX)
```

---

## 🧪 Testing

The security-critical helpers in `utils.py` have unit tests (no extra installs needed):

```bash
python -m unittest discover -s tests -v
# Ran 29 tests ... OK
```

CI (`.github/workflows/ci.yml`) compiles every Python file and runs these tests on each push.

---

## 💡 How It Works

1. User uploads a CSV/Excel file — validated and loaded into memory
2. A dashboard instantly profiles the dataset (shape, missing values, duplicates, memory)
3. A LangChain pandas dataframe agent is initialized with **safe code execution** (`allow_dangerous_code=False`)
4. Natural language questions are converted into safe pandas operations and executed autonomously
5. Visualizations auto-select valid chart types based on column data type
6. SQL queries run via DuckDB in-memory with read-only validation
7. The LLM analyzes dataset statistics to produce a structured executive report

---

## ⚠️ Security Notes

- Uploaded data is held in **process memory only** — nothing is written to disk
- Chat history and reports are stored in `st.session_state` and cleared on session end
- The AI agent cannot execute arbitrary system commands
- SQL is strictly read-only — no `DROP`, `DELETE`, `INSERT`, `UPDATE`, or `ALTER`
- Error messages never expose file paths or API keys

---

## Author

Mehul Vishwakarma — see [LICENSE](LICENSE) (MIT).