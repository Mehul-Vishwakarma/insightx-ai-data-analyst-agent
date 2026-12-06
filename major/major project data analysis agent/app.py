
import os
import io
import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_experimental.agents import create_pandas_dataframe_agent

# =====================================================
# 1. CONFIGURATION
# =====================================================

load_dotenv()

st.set_page_config(
    page_title="InsightX | AI Data Analyst",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. CUSTOM CSS - PREMIUM UI
# =====================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #1b1940 0%, transparent 40%),
        linear-gradient(135deg, #090d19, #101426 55%, #111827);
    color: #f1f5f9;
}

/* Remove top header background */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111629, #17152b);
    border-right: 1px solid #292d4b;
}

/* Sidebar text */
section[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

/* Main heading */
.hero-title {
    font-size: 46px;
    font-weight: 850;
    letter-spacing: -2px;
    background: linear-gradient(90deg, #60a5fa, #a78bfa, #22d3ee);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: fadeUp 0.9s ease-out;
}

.hero-subtitle {
    color: #9ca3af;
    font-size: 16px;
    margin-top: -10px;
    margin-bottom: 25px;
}

/* Animations */
@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes pulseGlow {
    0%, 100% {
        box-shadow: 0 0 10px rgba(139,92,246,0.10);
    }
    50% {
        box-shadow: 0 0 22px rgba(139,92,246,0.28);
    }
}

/* Dashboard cards */
div[data-testid="stMetric"] {
    background: rgba(30, 41, 75, 0.55);
    border: 1px solid rgba(129, 140, 248, 0.23);
    border-radius: 16px;
    padding: 20px;
    transition: all 0.3s ease;
    animation: fadeUp 0.8s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #818cf8;
    animation: pulseGlow 2s infinite;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(100deg, #6366f1, #9333ea);
    color: white;
    border: 1px solid transparent;
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.25s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 22px rgba(139,92,246,0.35);
    border-color: #a78bfa;
    color: white;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #171d32;
    border-radius: 10px;
    color: #ffffff;
    border-color: #343b5b;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(99,102,241,0.07);
    border: 1px dashed #818cf8;
    border-radius: 16px;
    padding: 15px;
    transition: all 0.3s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #22d3ee;
    background: rgba(99,102,241,0.13);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    background: rgba(30,41,59,0.55);
    padding: 9px;
    border-radius: 13px;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 9px;
    color: #cbd5e1;
    padding: 10px 17px;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(100deg, #4f46e5, #7c3aed);
    color: white !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: transparent;
}

/* Section cards */
.panel {
    background: rgba(30,41,75,0.48);
    border: 1px solid rgba(129,140,248,0.19);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 15px;
    animation: fadeUp 0.6s ease;
}

.panel-title {
    color: #c4b5fd;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 8px;
}

.muted {
    color: #94a3b8;
    font-size: 13px;
}

.stAlert {
    border-radius: 12px;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #343b5b;
    border-radius: 12px;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(30,41,75,0.6);
    border: 1px solid rgba(129,140,248,0.15);
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 10px;
}

/* Divider */
hr {
    border-color: #303653;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. HELPER FUNCTIONS
# =====================================================

def get_api_key():
    """Get API key from environment, Streamlit secrets or sidebar."""

    key = os.getenv("GROQ_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            key = None

    return key or ""


def format_bytes(size):
    return f"{size / (1024 * 1024):.2f} MB"


def initialize_chat():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


# =====================================================
# 4. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 20px 0;">
        <div style="font-size:31px;font-weight:850;
        background:linear-gradient(90deg,#60a5fa,#a78bfa);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent;">
            ✦ InsightX
        </div>
        <div style="color:#94a3b8;font-size:12px;">
            INTELLIGENT DATA ANALYTICS
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### ⚙️ Configuration")

    groq_api_key = get_api_key()

    if not groq_api_key:
        groq_api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="REDACTED_GROQ_API_KEY"
        )
    else:
        st.success("API key configured")

    st.divider()

    st.markdown("### 📊 Workspace")

    st.markdown("""
    <div class="panel">
        <div class="muted">PLATFORM STATUS</div>
        <h3 style="color:#34d399;margin:5px 0;">● Ready</h3>
        <div class="muted">AI Data Analysis Workspace</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    st.markdown("""
    <div style="color:#64748b;font-size:12px;text-align:center;">
        InsightX v1.0.0<br>
        Built with Python & Streamlit
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 5. MAIN HEADER
# =====================================================

st.markdown(
    '<div class="hero-title">✦ InsightX AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Transform raw data into intelligent business decisions.'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# 6. FILE UPLOAD
# =====================================================

st.markdown("### 📂 Upload Your Dataset")

uploaded = st.file_uploader(
    "Drag and drop your CSV or Excel file",
    type=["csv", "xlsx"],
    help="Upload a CSV or XLSX file to begin analysis."
)

if not uploaded:
    st.markdown("""
    <div class="panel" style="text-align:center;padding:35px;">
        <div style="font-size:42px;">☁️</div>
        <h3 style="color:#c4b5fd;">Your Data. Your Intelligence.</h3>
        <p class="muted">
            Upload a dataset to unlock AI-powered insights,
            interactive visualizations and business reports.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# =====================================================
# 7. READ DATASET
# =====================================================

try:
    if uploaded.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)

    if df.empty:
        st.warning("Your uploaded dataset is empty.")
        st.stop()

except Exception as e:
    st.error(f"Unable to read dataset: {e}")
    st.stop()


# =====================================================
# 8. DATASET OVERVIEW
# =====================================================

st.markdown("### 📈 Dataset Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", f"{len(df):,}")

with col2:
    st.metric("Total Columns", len(df.columns))

with col3:
    st.metric("Missing Values", f"{df.isnull().sum().sum():,}")

with col4:
    st.metric("Duplicate Rows", f"{df.duplicated().sum():,}")

st.markdown(
    f'<div class="muted">📄 {uploaded.name} '
    f'&nbsp; | &nbsp; 💾 {format_bytes(uploaded.size)}'
    f' &nbsp; | &nbsp; 🟢 Dataset loaded successfully</div>',
    unsafe_allow_html=True
)

with st.expander("👁️ Preview Dataset"):
    st.dataframe(df.head(100), use_container_width=True)

with st.expander("🔍 Column Information"):
    info_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(info_df, use_container_width=True)


# =====================================================
# 9. INITIALIZE AI
# =====================================================

llm = None
agent = None

if groq_api_key:

    try:
        llm = ChatGroq(
            groq_api_key=groq_api_key,
            model="qwen/qwen3.8-27b",
            temperature=0
        )

        agent = create_pandas_dataframe_agent(
            llm,
            df,
            verbose=False,
            allow_dangerous_code=True,
            handle_parsing_errors=True
        )

    except Exception as e:
        st.error(f"AI initialization failed: {e}")

else:
    st.warning(
        "Enter your Groq API key in the sidebar to activate AI features."
    )


# =====================================================
# 10. APPLICATION TABS
# =====================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🤖 Ask AI",
    "📊 Visualizations",
    "💻 SQL Lab",
    "📑 AI Reports"
])


# =====================================================
# TAB 1 - ASK AI
# =====================================================

with tab1:

    st.markdown("### 🤖 AI Data Analyst")

    st.markdown(
        '<p class="muted">Ask questions about your dataset '
        'using natural language.</p>',
        unsafe_allow_html=True
    )

    # Suggested questions
    st.markdown("#### ✨ Suggested Questions")

    suggestions = [
        "Summarize this dataset",
        "Find important trends",
        "Identify missing values and anomalies",
        "Which columns have the highest values?"
    ]

    suggestion_cols = st.columns(2)

    for i, suggestion in enumerate(suggestions):
        with suggestion_cols[i % 2]:
            if st.button(suggestion, key=f"suggestion_{i}",
                         use_container_width=True):
                st.session_state.pending_question = suggestion

    initialize_chat()

    # Chat history
    st.markdown("#### 💬 Conversation")

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    question = st.chat_input(
        "Ask anything about your dataset..."
    )

    if "pending_question" in st.session_state:
        question = st.session_state.pop("pending_question")

    if question:

        if not agent:
            st.error("Please configure your Groq API key first.")

        else:
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("✦ InsightX is analyzing your data..."):

                    try:
                        response = agent.invoke({
                            "input": question
                        })

                        answer = response["output"]

                        st.markdown(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:
                        st.error(f"Analysis failed: {e}")


# =====================================================
# TAB 2 - VISUALIZATIONS
# =====================================================

with tab2:

    st.markdown("### 📊 Interactive Data Visualization")

    st.markdown(
        '<p class="muted">Explore your data through '
        'interactive charts and visual analytics.</p>',
        unsafe_allow_html=True
    )

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        chart_type = st.selectbox(
            "Select Chart Type",
            [
                "Histogram",
                "Bar Chart",
                "Line Chart",
                "Scatter Plot",
                "Box Plot",
                "Pie Chart"
            ]
        )

    with chart_col2:
        st.selectbox(
            "Chart Theme",
            ["Plotly Dark", "Default", "Presentation"],
            key="chart_theme"
        )

    available_columns = df.columns.tolist()

    if chart_type == "Histogram":

        col = st.selectbox(
            "Select numeric column",
            numeric_columns,
            key="hist_col"
        ) if numeric_columns else None

        if col:
            fig = px.histogram(
                df,
                x=col,
                title=f"Distribution of {col}",
                template="plotly_dark",
                color_discrete_sequence=["#818cf8"]
            )

            fig.update_layout(bargap=0.12)
            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No numeric columns available.")

    elif chart_type == "Bar Chart":

        col = st.selectbox(
            "Select column",
            available_columns,
            key="bar_col"
        )

        top_n = st.slider(
            "Number of categories",
            min_value=5,
            max_value=30,
            value=10
        )

        counts = df[col].astype(str).value_counts().head(top_n)

        fig = px.bar(
            x=counts.index,
            y=counts.values,
            title=f"Top Categories - {col}",
            labels={"x": col, "y": "Count"},
            template="plotly_dark",
            color=counts.values,
            color_continuous_scale="Purples"
        )

        st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Line Chart":

        if numeric_columns:

            col = st.selectbox(
                "Select numeric column",
                numeric_columns,
                key="line_col"
            )

            fig = px.line(
                df,
                y=col,
                title=f"Trend Analysis - {col}",
                template="plotly_dark",
                markers=True
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No numeric columns available.")

    elif chart_type == "Scatter Plot":

        if len(numeric_columns) >= 2:

            x_col, y_col = st.columns(2)

            with x_col:
                x = st.selectbox(
                    "X Axis",
                    numeric_columns,
                    key="scatter_x"
                )

            with y_col:
                y = st.selectbox(
                    "Y Axis",
                    numeric_columns,
                    index=1,
                    key="scatter_y"
                )

            fig = px.scatter(
                df,
                x=x,
                y=y,
                title=f"{x} vs {y}",
                template="plotly_dark",
                color_discrete_sequence=["#a78bfa"]
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("At least two numeric columns are required.")

    elif chart_type == "Box Plot":

        if numeric_columns:

            col = st.selectbox(
                "Select numeric column",
                numeric_columns,
                key="box_col"
            )

            fig = px.box(
                df,
                y=col,
                title=f"Outlier Analysis - {col}",
                template="plotly_dark",
                points="outliers"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No numeric columns available.")

    elif chart_type == "Pie Chart":

        if categorical_columns:

            col = st.selectbox(
                "Select category",
                categorical_columns,
                key="pie_col"
            )

            counts = df[col].astype(str).value_counts().head(10)

            fig = px.pie(
                names=counts.index,
                values=counts.values,
                title=f"Category Distribution - {col}",
                template="plotly_dark",
                hole=0.45
            )

            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No categorical columns available.")

    st.divider()

    st.markdown("#### 📋 Statistical Summary")

    st.dataframe(
        df.describe(include="all").T,
        use_container_width=True
    )


# =====================================================
# TAB 3 - SQL LAB
# =====================================================

with tab3:

    st.markdown("### 💻 SQL Query Lab")

    st.markdown(
        '<p class="muted">Run SQL queries directly on your '
        'uploaded dataset using DuckDB.</p>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">⚡ SQL Workspace</div>
        <div class="muted">
            Table name: <b>data</b> &nbsp; | &nbsp;
            Engine: DuckDB
        </div>
    </div>
    """, unsafe_allow_html=True)

    sql = st.text_area(
        "Write your SQL query",
        value="SELECT * FROM data LIMIT 10",
        height=170,
        key="sql_editor"
    )

    col_run, col_clear = st.columns([1, 1])

    with col_run:
        run_sql = st.button(
            "▶ Execute Query",
            use_container_width=True
        )

    with col_clear:
        if st.button(
            "↻ Reset Query",
            use_container_width=True
        ):
            st.session_state.sql_editor = (
                "SELECT * FROM data LIMIT 10"
            )
            st.rerun()

    if run_sql:

        try:
            query = sql.strip().rstrip(";")

            # Only allow read-only queries
            if not query.lower().startswith(("select", "with")):
                st.error("Only SELECT and WITH queries are allowed.")

            else:
                with st.spinner("Executing SQL query..."):

                    con = duckdb.connect(database=":memory:")
                    con.register("data", df)

                    result = con.execute(query).df()

                    con.close()

                st.success(
                    f"Query executed successfully! "
                    f"{len(result)} rows returned."
                )

                st.markdown("#### 📊 Query Results")

                st.dataframe(
                    result,
                    use_container_width=True
                )

                st.download_button(
                    "⬇ Download Query Results",
                    data=result.to_csv(index=False).encode("utf-8"),
                    file_name="insightx_sql_results.csv",
                    mime="text/csv"
                )

        except Exception as e:
            st.error(f"SQL Error: {e}")

    with st.expander("📚 SQL Examples"):

        st.code("""
-- View first 10 rows
SELECT * FROM data LIMIT 10;

-- Count total records
SELECT COUNT(*) FROM data;

-- View column values
SELECT * FROM data LIMIT 20;

-- Group and count
SELECT column_name, COUNT(*)
FROM data
GROUP BY column_name;
        """, language="sql")


# =====================================================
# TAB 4 - AI EXECUTIVE REPORT
# =====================================================

with tab4:

    st.markdown("### 📑 AI Executive Intelligence Report")

    st.markdown(
        '<p class="muted">Generate business insights '
        'and strategic recommendations from your data.</p>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="panel">
        <div class="panel-title">✦ Executive Report Generator</div>
        <div class="muted">
            Generate a structured analysis of your uploaded dataset.
            Your report includes key metrics, trends, anomalies and
            actionable business recommendations.
        </div>
    </div>
    """, unsafe_allow_html=True)

    report_format = st.selectbox(
        "Report Type",
        [
            "Complete Executive Report",
            "Business Insights",
            "Trend Analysis",
            "Anomaly Analysis"
        ]
    )

    generate = st.button(
        "✦ Generate AI Report",
        use_container_width=True
    )

    if generate:

        if not llm:
            st.error("Please configure your Groq API key first.")

        else:

            try:

                stats = df.describe(
                    include="all"
                ).to_string()

                sample = df.head(10).to_string()

                summary_prompt = f"""
You are a professional business data analyst.

Analyze this dataset and prepare a {report_format}.

Include the following where relevant:

1. Executive Overview
2. Key Metrics and Findings
3. Important Trends and Patterns
4. Missing Values and Data Quality
5. Potential Anomalies and Outliers
6. Business Recommendations
7. Final Conclusion

Dataset Shape: {df.shape}

Columns: {list(df.columns)}

Statistical Summary:
{stats}

Sample Records:
{sample}

Important:
- Use clear professional language.
- Include numerical evidence wherever available.
- Never invent findings or numbers.
- Distinguish potential anomalies from confirmed errors.
- Make practical recommendations based on the actual data.
"""

                with st.spinner(
                    "✦ InsightX is generating your executive report..."
                ):

                    response = llm.invoke(summary_prompt)

                    report = response.content

                st.session_state.latest_report = report

                st.success("Executive report generated successfully!")

            except Exception as e:
                st.error(f"Report generation failed: {e}")

    # Display report
    if "latest_report" in st.session_state:

        st.divider()

        st.markdown("#### 📄 Generated Report")

        st.markdown(
            f'<div class="panel">{st.session_state.latest_report}</div>',
            unsafe_allow_html=False
        )

        st.download_button(
            "⬇ Download Executive Report",
            data=st.session_state.latest_report,
            file_name="InsightX_Executive_Report.md",
            mime="text/markdown",
            use_container_width=True
        )

        st.download_button(
            "⬇ Download Report as TXT",
            data=st.session_state.latest_report,
            file_name="InsightX_Report.txt",
            mime="text/plain",
            use_container_width=True
        )


# =====================================================
# 11. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;color:#64748b;">
    <div style="font-size:18px;font-weight:700;color:#a78bfa;">
        ✦ InsightX AI
    </div>
    Intelligent Analytics • AI-Powered Insights • Smart Decisions
    <br><br>
    <span style="font-size:12px;">
        Built with Python | Streamlit | DuckDB | Groq AI | Plotly
    </span>
</div>
""", unsafe_allow_html=True)
