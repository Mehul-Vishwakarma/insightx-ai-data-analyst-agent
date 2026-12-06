# 🤖 AI Data Analyst Agent

An AI-powered data analysis assistant that turns raw CSV/Excel files into instant insights — ask questions in plain English, generate visualizations, run SQL queries, and export executive-ready reports, all in one app.

🔗 **Live Demo:** [Try it on Hugging Face Spaces](https://huggingface.co/spaces/atin-ds-choudhary/ai-data-analyst-agent)

---

## 🚀 Features

- **📊 Instant Dataset Dashboard** — On upload, instantly see Rows, Columns, Missing Values, Duplicate Rows, and Memory Usage as metric cards.
- **📋 Dataset Profiling Tab** — Full column-level profile showing data type, missing %, unique values, and sample values. Includes numeric statistics and top category breakdowns.
- **💬 Natural Language Q&A with Chat History** — Ask business questions in plain English. Answers are powered by a LangChain agent and displayed in a ChatGPT-style conversation with full history using `st.session_state`.
- **📈 Smart Visualizations** — Chart options auto-adjust based on column type: Histogram/Box Plot/Line for numeric, Bar Chart/Pie Chart for categorical. Powered by Plotly.
- **🗄️ SQL Query Engine** — Run SQL directly on your uploaded dataset using an in-memory DuckDB engine. Includes proper error handling for invalid queries.
- **📄 Executive Report Generation** — Auto-generates a structured report covering dataset overview, key metrics, trends, anomalies, category insights, correlations, and business recommendations. Downloadable as a text file.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| LLM | Groq (Llama 3.1 8B Instant) |
| Agent Framework | LangChain + LangChain Experimental |
| Data Processing | Pandas, DuckDB |
| Visualization | Plotly |
| Frontend / Deployment | Streamlit |
| Environment Management | python-dotenv |

---

## 📸 Demo Walkthrough

### 1. Dataset Dashboard
Upload any CSV/Excel and instantly see key dataset metrics — rows, columns, missing values, duplicates, and memory usage.

![Dashboard Demo](s_main.png)

### 2. Ask Natural Language Questions
Ask questions like *"Which studio has the highest average revenue?"* — the agent autonomously writes and executes pandas code to find the answer. Full chat history is preserved in the session.

![Q&A Demo](s_qa.png)

### 3. Dataset Info Tab
Full column-level profiling — data types, missing %, unique value counts, and sample values at a glance.

![Dataset Info Demo](s_viz.png)

### 4. Smart Visualizations
Pick any column — numeric columns show Histogram/Box Plot/Line options, categorical columns show Bar Chart/Pie Chart. No mismatched chart options.

![Visualization Demo](s_viz2.png)

### 5. SQL Query Engine
Run standard SQL on your uploaded dataset with DuckDB. Invalid queries show a clean error message instead of crashing.

![SQL Query Demo](s_sqlquery.png)

### 6. Executive Report
One click generates a full executive summary with 7 sections including business recommendations. Download as a text file.

![Report Demo](s_summary.png)

---

## ⚙️ Setup & Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-data-analyst-agent.git
cd ai-data-analyst-agent

# Install dependencies
pip install -r requirements.txt

# Add your Groq API key
echo "GROQ_API_KEY=your_key_here" > .env

# Run the app
streamlit run app.py
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

---

## 📂 Project Structure

```
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .gitignore          # Excludes .env and cache files
├── README.md
```

---

## 💡 How It Works

1. User uploads a CSV/Excel file — loaded with `@st.cache_data` for fast reruns.
2. A dashboard instantly profiles the dataset (shape, missing values, duplicates, memory).
3. A LangChain pandas dataframe agent is initialized with Groq's Llama 3 model.
4. Natural language questions are converted into pandas/Python operations and executed autonomously, with full chat history stored in `st.session_state`.
5. Visualizations auto-select valid chart types based on column data type.
6. SQL queries run via DuckDB directly on the uploaded data with error handling.
7. The LLM analyzes dataset statistics, missing values, correlations, and categories to produce a structured 7-section executive report.

---

## Author :
Atin Choudhary  
