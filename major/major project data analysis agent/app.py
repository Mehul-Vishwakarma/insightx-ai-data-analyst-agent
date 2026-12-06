import os
import re
from pathlib import Path
import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px

from dotenv import load_dotenv

# from langchain_groq import ChatGroq  # COMMENTED OUT - using Gemini instead
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents import create_pandas_dataframe_agent

# =====================================================
# 1. CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env", encoding="utf-8")

st.set_page_config(
    page_title="InsightX | AI Data Analyst",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. SECURITY CONFIGURATION
# =====================================================

ALLOWED_SQL_PREFIXES = ("select", "with")

DANGEROUS_SQL_KEYWORDS = [
    "drop", "delete", "insert", "update", "alter", "create",
    "truncate", "replace", "attach", "detach", "pragma",
    "copy", "export", "import", "load", "unload"
]

MAX_SQL_RESULT_ROWS = 10000
MAX_CHAT_HISTORY = 100


def validate_sql_query(query: str) -> tuple[bool, str]:
    """Validate SQL query for safety."""
    if not query or not query.strip():
        return False, "Query cannot be empty."

    query_clean = query.strip().rstrip(";").strip()
    query_lower = query_clean.lower()

    if not query_lower.startswith(ALLOWED_SQL_PREFIXES):
        return False, "Only SELECT and WITH queries are allowed for security."

    for keyword in DANGEROUS_SQL_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, query_lower):
            return False, f"SQL keyword '{keyword.upper()}' is not allowed."

    # Block multiple statements (semicolons not at the very end)
    if query_clean.endswith(";"):
        has_internal_semicolon = ";" in query_clean[:-1]
    else:
        has_internal_semicolon = ";" in query_clean

    if has_internal_semicolon:
        return False, "Multiple SQL statements are not allowed."

    return True, ""


def sanitize_error_message(error: Exception) -> str:
    """Sanitize error messages to avoid leaking system details."""
    msg = str(error)
    msg = re.sub(r'[A-Za-z]:\\[^\s]*', '[path]', msg)
    msg = re.sub(r'/[^\s]*', '[path]', msg)
    msg = re.sub(r'gsk_[a-zA-Z0-9]+', '[REDACTED]', msg)
    msg = re.sub(r'sk-[a-zA-Z0-9]+', '[REDACTED]', msg)
    return msg[:200]


def validate_api_key(key: str, provider: str = "gemini") -> bool:
    """Basic validation for API key format."""
    if not key or not key.strip():
        return False
    key = key.strip()
    if provider == "groq":
        # Groq keys start with 'gsk_' and are at least 20 chars
        return key.startswith("gsk_") and len(key) >= 20
    else:  # gemini
        # Google Gemini keys start with 'AIza' and are at least 20 chars
        return key.startswith("AIza") and len(key) >= 20


# =====================================================
# 3. CUSTOM CSS - MODERN PREMIUM UI
# =====================================================

st.markdown("""
<style>

/* Import modern font */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Main application */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #1e1b4b 0%, transparent 40%),
        linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f172a 100%);
    color: #f8fafc;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Remove top header background */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Main content padding */
.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1400px;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid #334155;
    font-family: 'Inter', sans-serif;
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}

/* Hero Section */
.hero-container {
    text-align: center;
    padding: 3rem 0 2rem 0;
    animation: fadeUp 0.8s ease-out;
}

.hero-title {
    font-size: 52px;
    font-weight: 800;
    letter-spacing: -1px;
    background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #22d3ee 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    color: #94a3b8;
    font-size: 18px;
    font-weight: 400;
    margin-bottom: 2rem;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Feature badges */
.feature-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    margin: 2px;
}

.feature-ai {
    background: rgba(139, 92, 246, 0.15);
    color: #a78bfa;
    border: 1px solid rgba(139, 92, 246, 0.3);
}

.feature-chart {
    background: rgba(59, 130, 246, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.3);
}

.feature-sql {
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
}

.feature-report {
    background: rgba(236, 72, 153, 0.15);
    color: #f472b6;
    border: 1px solid rgba(236, 72, 153, 0.3);
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: rgba(30, 41, 59, 0.6);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 20px;
    transition: all 0.3s ease;
    backdrop-filter: blur(10px);
}

div[data-testid="stMetric"]:hover {
    border-color: rgba(139, 92, 246, 0.4);
    transform: translateY(-4px);
    box-shadow: 0 10px 30px -10px rgba(139, 92, 246, 0.2);
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.6rem 1.2rem;
    transition: all 0.25s ease;
    font-family: 'Inter', sans-serif;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px -5px rgba(79, 70, 229, 0.4);
    background: linear-gradient(135deg, #4338ca 0%, #6d28d9 100%);
}

.stButton > button:active {
    transform: translateY(0);
}

/* Secondary buttons */
.stButton > button[kind="secondary"],
div[data-testid="stButton"] button {
    background: rgba(30, 41, 59, 0.6);
    border: 1px solid rgba(148, 163, 184, 0.2);
}

.stButton > button[kind="secondary"]:hover,
div[data-testid="stButton"] button:hover {
    background: rgba(51, 65, 85, 0.8);
    border-color: rgba(139, 92, 246, 0.5);
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"],
.stNumberInput input {
    background-color: rgba(30, 41, 59, 0.6);
    border-radius: 10px;
    color: #ffffff;
    border: 1px solid rgba(148, 163, 184, 0.2);
    font-family: 'Inter', sans-serif;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #818cf8;
    box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.2);
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(99, 102, 241, 0.08);
    border: 2px dashed rgba(139, 92, 246, 0.4);
    border-radius: 16px;
    padding: 25px;
    text-align: center;
    transition: all 0.3s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: #a78bfa;
    background: rgba(99, 102, 241, 0.15);
    transform: scale(1.02);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(30, 41, 59, 0.4);
    padding: 8px;
    border-radius: 14px;
    border: 1px solid rgba(148, 163, 184, 0.1);
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 10px;
    color: #94a3b8;
    padding: 12px 20px;
    font-weight: 500;
    font-family: 'Inter', sans-serif;
    transition: all 0.25s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #cbd5e1;
    background: rgba(148, 163, 184, 0.1);
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
    color: white !important;
    box-shadow: 0 4px 15px -5px rgba(79, 70, 229, 0.4);
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: transparent;
}

/* Panel cards */
.panel {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}

.panel:hover {
    border-color: rgba(139, 92, 246, 0.3);
}

.panel-title {
    color: #c4b5fd;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.muted {
    color: #94a3b8;
    font-size: 13px;
    font-weight: 400;
}

/* Alerts */
.stAlert {
    border-radius: 12px;
    border: 1px solid rgba(148, 163, 184, 0.2);
    background: rgba(30, 41, 59, 0.6);
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 12px;
    overflow: hidden;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
    backdrop-filter: blur(10px);
}

[data-testid="stChatMessage"][data-testid="stChatMessage-content"] {
    color: #f8fafc;
}

/* Divider */
hr {
    border-color: rgba(148, 163, 184, 0.15);
    margin: 2rem 0;
}

/* Security badge */
.security-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
}

.security-safe {
    background: rgba(34, 197, 94, 0.15);
    color: #4ade80;
    border: 1px solid rgba(34, 197, 94, 0.3);
}

.security-warning {
    background: rgba(251, 146, 60, 0.15);
    color: #fb923c;
    border: 1px solid rgba(251, 146, 60, 0.3);
}

/* Feature grid */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin: 2rem 0;
}

.feature-card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 20px;
    padding: 24px;
    transition: all 0.3s ease;
    backdrop-filter: blur(10px);
}

.feature-card:hover {
    border-color: rgba(139, 92, 246, 0.4);
    transform: translateY(-4px);
    box-shadow: 0 12px 40px -12px rgba(0, 0, 0, 0.3);
}

.feature-icon {
    font-size: 32px;
    margin-bottom: 16px;
    display: block;
}

.feature-title {
    font-size: 20px;
    font-weight: 700;
    color: #f8fafc;
    margin-bottom: 8px;
}

.feature-desc {
    color: #94a3b8;
    font-size: 14px;
    line-height: 1.5;
}

/* Footer */
.footer {
    text-align: center;
    padding: 2rem 0;
    color: #64748b;
    border-top: 1px solid rgba(148, 163, 184, 0.1);
    margin-top: 3rem;
}

.footer-brand {
    font-size: 18px;
    font-weight: 700;
    color: #a78bfa;
    margin-bottom: 4px;
}

/* Empty state */
.empty-state {
    text-align: center;
    padding: 4rem 2rem;
    animation: fadeUp 0.8s ease-out;
}

.empty-icon {
    font-size: 64px;
    margin-bottom: 1rem;
    display: block;
    opacity: 0.6;
}

.empty-title {
    font-size: 28px;
    font-weight: 700;
    color: #f8fafc;
    margin-bottom: 8px;
}

.empty-desc {
    color: #94a3b8;
    font-size: 16px;
    max-width: 500px;
    margin: 0 auto 2rem auto;
    line-height: 1.6;
}

/* Suggestion buttons */
.stButton > button {
    width: 100%;
    text-align: left;
    padding: 12px 16px;
    font-size: 14px;
}

/* Spinner overlay */
.stSpinner {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 2rem;
}

/* Responsive */
@media (max-width: 768px) {
    .hero-title {
        font-size: 36px;
    }
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. HELPER FUNCTIONS
# =====================================================

def get_api_key(provider: str = "gemini"):
    """Get API key from environment, Streamlit secrets or sidebar."""
    if provider == "groq":
        key = os.getenv("GROQ_API_KEY")
        if not key:
            try:
                key = st.secrets.get("GROQ_API_KEY")
            except Exception:
                key = None
    else:  # gemini
        key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            try:
                key = st.secrets.get("GOOGLE_API_KEY") or st.secrets.get("GEMINI_API_KEY")
            except Exception:
                key = None
    return key or ""


def format_bytes(size):
    return f"{size / (1024 * 1024):.2f} MB"


def initialize_chat():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "df_loaded" not in st.session_state:
        st.session_state.df_loaded = False
    if "current_df_name" not in st.session_state:
        st.session_state.current_df_name = None


def reset_state_on_new_upload(new_file_name: str):
    """Reset session state when a new file is uploaded to avoid stale data."""
    if st.session_state.get("current_df_name") != new_file_name:
        st.session_state.chat_history = []
        st.session_state.pop("latest_report", None)
        st.session_state.pop("agent", None)
        st.session_state.pop("llm", None)
        st.session_state.df_loaded = True
        st.session_state.current_df_name = new_file_name


# =====================================================
# 4. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:20px 0 24px 0; text-align: center;">
        <div style="font-size:34px;font-weight:800;
        background:linear-gradient(135deg,#60a5fa 0%,#a78bfa 100%);
        -webkit-background-clip:text;
        -webkit-text-fill-color:transparent; margin-bottom:8px;">
            ✦ InsightX
        </div>
        <div style="color:#94a3b8;font-size:12px;font-weight:500; letter-spacing: 1px;">
            INTELLIGENT DATA ANALYTICS
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### ⚙️ Configuration")
    st.markdown('<div class="muted" style="margin-bottom: 12px;">Connect your AI provider</div>', unsafe_allow_html=True)

    # AI Provider selection
    ai_provider = st.selectbox(
        "AI Provider",
        ["Gemini (Google)", "Groq"],
        index=0,
        key="ai_provider"
    )

    if ai_provider == "Gemini (Google)":
        provider_key = "gemini"
        key_label = "Gemini / Google API Key"
        key_placeholder = "AIza..."
    else:
        provider_key = "groq"
        key_label = "Groq API Key"
        key_placeholder = "gsk_..."

    # Detect provider change and reset AI state
    previous_provider = st.session_state.get("previous_ai_provider")
    if previous_provider and previous_provider != provider_key:
        st.session_state.pop("agent", None)
        st.session_state.pop("llm", None)
        st.session_state.pop("api_key", None)
        st.session_state.ai_provider = provider_key
    st.session_state.previous_ai_provider = provider_key

    api_key = get_api_key(provider_key)

    if not api_key:
        api_key = st.text_input(
            key_label,
            type="password",
            placeholder=key_placeholder,
            label_visibility="collapsed"
        )

        if api_key:
            if validate_api_key(api_key, provider_key):
                st.markdown('<div class="security-badge security-safe">✓ Valid format</div>', unsafe_allow_html=True)
                st.session_state.api_key = api_key
                st.session_state.ai_provider = provider_key
            else:
                st.markdown(f'<div class="security-badge security-warning">✗ Invalid format ({provider_key})</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="security-badge security-safe">✓ From environment</div>', unsafe_allow_html=True)
        st.session_state.api_key = api_key
        st.session_state.ai_provider = provider_key

    st.divider()

    st.markdown("### 📊 Workspace")
    st.markdown("""
    <div class="panel">
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <div style="width: 8px; height: 8px; background: #34d399; border-radius: 50%;"></div>
            <div class="muted" style="font-size: 12px;">System Status</div>
        </div>
        <div style="font-size: 14px; font-weight: 600; color: #34d399;">● Ready</div>
        <div class="muted" style="font-size: 12px; margin-top: 4px;">AI Data Analysis Workspace</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    # Security status
    st.markdown("### 🔒 Security")
    st.markdown("""
    <div class="panel">
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">SANDBOXED</span>
            <span class="muted">Code execution</span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">BLOCKED</span>
            <span class="muted">SQL injection</span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">SANITIZED</span>
            <span class="muted">Error messages</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""<div style="color:#64748b;font-size:11px;text-align:center;margin-top:16px;">
        InsightX v2.0.0<br>
        Secure • Fast • Intelligent
    </div>""", unsafe_allow_html=True)


# =====================================================
# 5. MAIN HEADER
# =====================================================

st.markdown("""
<div class="hero-container">
    <div class="hero-title">✦ InsightX AI</div>
    <div class="hero-subtitle">Transform raw data into intelligent business decisions</div>
    <div style="display: flex; justify-content: center; gap: 8px; flex-wrap: wrap;">
        <span class="feature-badge feature-ai">🤖 Ask AI</span>
        <span class="feature-badge feature-chart">📊 Visualize</span>
        <span class="feature-badge feature-sql">💻 SQL Lab</span>
        <span class="feature-badge feature-report">📑 Reports</span>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 6. FILE UPLOAD
# =====================================================

st.markdown("### 📂 Upload Your Dataset")

uploaded = st.file_uploader(
    "Drag and drop your CSV or Excel file",
    type=["csv", "xlsx"],
    help="Upload a CSV or XLSX file to begin analysis.",
    label_visibility="collapsed"
)

if not uploaded:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">☁️</div>
        <div class="empty-title">Your Data. Your Intelligence.</div>
        <div class="empty-desc">
            Upload a dataset to unlock AI-powered insights,
            interactive visualizations, SQL queries, and
            executive reports — all in one secure workspace.
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Reset state if new file uploaded
reset_state_on_new_upload(uploaded.name)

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
    st.error("Unable to read dataset. Please check the file format and try again.")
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
    f'<div style="display: flex; justify-content: space-between; align-items: center; color: #94a3b8; font-size: 13px; margin-top: 8px;">'
    f'<span>📄 {uploaded.name}</span>'
    f'<span>💾 {format_bytes(uploaded.size)}</span>'
    f'<span style="color: #34d399;">🟢 Loaded successfully</span>'
    f'</div>',
    unsafe_allow_html=True
)

with st.expander("👁️ Preview Dataset", expanded=False):
    st.dataframe(df.head(100), use_container_width=True)

with st.expander("🔍 Column Information", expanded=False):
    info_df = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })
    st.dataframe(info_df, use_container_width=True)


# =====================================================
# 9. INITIALIZE AI (SECURE)
# =====================================================

llm = None
agent = None

api_key = st.session_state.get("api_key") or get_api_key(provider_key)
ai_provider = provider_key

if api_key:
    if validate_api_key(api_key, ai_provider):
        try:
            if ai_provider == "groq":
                # from langchain_groq import ChatGroq  # COMMENTED OUT
                # Groq is disabled — only Gemini is active
                st.info("Groq provider is commented out. Please select Gemini.")
                # Do NOT overwrite session state with None — preserve existing agent
            else:
                llm = ChatGoogleGenerativeAI(
                    google_api_key=api_key,
                    model="gemini-1.5-flash",
                    temperature=0
                )
                # SECURITY FIX: allow_dangerous_code=False to prevent RCE
                agent = create_pandas_dataframe_agent(
                    llm,
                    df,
                    verbose=False,
                    allow_dangerous_code=False,
                    handle_parsing_errors=True
                )

                st.session_state.agent = agent
                st.session_state.llm = llm
                st.session_state.api_key = api_key

        except Exception as e:
            st.error("AI initialization failed. Please check your API key.")
    else:
        st.warning(f"Please enter a valid {ai_provider} API key.")
else:
    st.info("👈 Enter your API key in the sidebar to activate AI features.")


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
    st.markdown('<p class="muted">Ask questions about your dataset using natural language.</p>', unsafe_allow_html=True)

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
            if st.button(suggestion, key=f"suggestion_{i}", use_container_width=True):
                st.session_state.pending_question = suggestion

    initialize_chat()

    # Chat history
    st.markdown("#### 💬 Conversation")
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    question = st.chat_input("Ask anything about your dataset...")

    if "pending_question" in st.session_state:
        question = st.session_state.pop("pending_question")

    if question:
        agent_instance = st.session_state.get("agent")
        if not agent_instance:
            st.error("Please configure your API key in the sidebar first.")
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
                        response = agent_instance.invoke({"input": question})
                        answer = response["output"]
                        st.markdown(answer)
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })
                        if len(st.session_state.chat_history) > MAX_CHAT_HISTORY:
                            st.session_state.chat_history = st.session_state.chat_history[-MAX_CHAT_HISTORY:]
                    except Exception as e:
                        st.error("Analysis failed. Please try rephrasing your question.")


# =====================================================
# TAB 2 - VISUALIZATIONS
# =====================================================

with tab2:

    st.markdown("### 📊 Interactive Data Visualization")
    st.markdown('<p class="muted">Explore your data through interactive charts and visual analytics.</p>', unsafe_allow_html=True)

    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    categorical_columns = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        chart_type = st.selectbox(
            "Select Chart Type",
            ["Histogram", "Bar Chart", "Line Chart", "Scatter Plot", "Box Plot", "Pie Chart"]
        )

    with chart_col2:
        st.selectbox("Chart Theme", ["Plotly Dark", "Default", "Presentation"], key="chart_theme")

    available_columns = df.columns.tolist()

    if chart_type == "Histogram":
        col = st.selectbox("Select numeric column", numeric_columns, key="hist_col") if numeric_columns else None
        if col:
            fig = px.histogram(df, x=col, title=f"Distribution of {col}", template="plotly_dark", color_discrete_sequence=["#818cf8"])
            fig.update_layout(bargap=0.12)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numeric columns available.")

    elif chart_type == "Bar Chart":
        col = st.selectbox("Select column", available_columns, key="bar_col")
        top_n = st.slider("Number of categories", min_value=5, max_value=30, value=10)
        counts = df[col].astype(str).value_counts().head(top_n)
        fig = px.bar(x=counts.index, y=counts.values, title=f"Top Categories - {col}",
                     labels={"x": col, "y": "Count"}, template="plotly_dark",
                     color=counts.values, color_continuous_scale="Purples")
        st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Line Chart":
        if numeric_columns:
            col = st.selectbox("Select numeric column", numeric_columns, key="line_col")
            fig = px.line(df, y=col, title=f"Trend Analysis - {col}", template="plotly_dark", markers=True)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numeric columns available.")

    elif chart_type == "Scatter Plot":
        if len(numeric_columns) >= 2:
            x_col, y_col = st.columns(2)
            with x_col:
                x = st.selectbox("X Axis", numeric_columns, key="scatter_x")
            with y_col:
                y = st.selectbox("Y Axis", numeric_columns, index=1, key="scatter_y")
            fig = px.scatter(df, x=x, y=y, title=f"{x} vs {y}", template="plotly_dark", color_discrete_sequence=["#a78bfa"])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("At least two numeric columns are required.")

    elif chart_type == "Box Plot":
        if numeric_columns:
            col = st.selectbox("Select numeric column", numeric_columns, key="box_col")
            fig = px.box(df, y=col, title=f"Outlier Analysis - {col}", template="plotly_dark", points="outliers")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numeric columns available.")

    elif chart_type == "Pie Chart":
        if categorical_columns:
            col = st.selectbox("Select category", categorical_columns, key="pie_col")
            counts = df[col].astype(str).value_counts().head(10)
            fig = px.pie(names=counts.index, values=counts.values, title=f"Category Distribution - {col}",
                         template="plotly_dark", hole=0.45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No categorical columns available.")

    st.divider()
    st.markdown("#### 📋 Statistical Summary")
    st.dataframe(df.describe(include="all").T, use_container_width=True)


# =====================================================
# TAB 3 - SQL LAB (SECURE)
# =====================================================

with tab3:

    st.markdown("### 💻 SQL Query Lab")
    st.markdown('<p class="muted">Run SQL queries directly on your uploaded dataset using DuckDB.</p>', unsafe_allow_html=True)

    st.markdown("""<div class="panel">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div class="panel-title">⚡ SQL Workspace</div>
            <div style="display: flex; gap: 12px;">
                <span class="security-badge security-safe">READ-ONLY</span>
                <span class="security-badge security-safe">DUCKDB</span>
            </div>
        </div>
        <div class="muted" style="margin-top: 8px;">
            Table name: <b>data</b> &nbsp;|&nbsp; Engine: DuckDB &nbsp;|&nbsp; Max results: 10,000 rows
        </div>
    </div>""", unsafe_allow_html=True)

    sql = st.text_area(
        "Write your SQL query",
        value="SELECT * FROM data LIMIT 10",
        height=170,
        key="sql_editor"
    )

    col_run, col_clear = st.columns([1, 1])
    with col_run:
        run_sql = st.button("▶ Execute Query", use_container_width=True)
    with col_clear:
        if st.button("↻ Reset Query", use_container_width=True):
            st.session_state.sql_editor = "SELECT * FROM data LIMIT 10"
            st.rerun()

    if run_sql:
        is_safe, error_msg = validate_sql_query(sql.strip())
        if not is_safe:
            st.error(f"Query rejected: {error_msg}")
        else:
            try:
                query = sql.strip().rstrip(";")
                with duckdb.connect(database=":memory:") as con:
                    con.register("data", df)
                    result = con.execute(query).df()
                    if len(result) > MAX_SQL_RESULT_ROWS:
                        result = result.head(MAX_SQL_RESULT_ROWS)
                        st.warning(f"Result limited to {MAX_SQL_RESULT_ROWS} rows for performance.")
                st.success(f"Query executed successfully! {len(result)} rows returned.")
                st.markdown("#### 📊 Query Results")
                st.dataframe(result, use_container_width=True)
                st.download_button(
                    "⬇ Download Query Results",
                    data=result.to_csv(index=False).encode("utf-8"),
                    file_name="insightx_sql_results.csv",
                    mime="text/csv"
                )
            except Exception as e:
                st.error(f"SQL Error: {sanitize_error_message(e)}")

    with st.expander("📚 SQL Examples"):
        st.code("""
-- View first 10 rows
SELECT * FROM data LIMIT 10;

-- Count total records
SELECT COUNT(*) FROM data;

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
    st.markdown('<p class="muted">Generate business insights and strategic recommendations from your data.</p>', unsafe_allow_html=True)

    st.markdown("""<div class="panel">
        <div class="panel-title">✦ Executive Report Generator</div>
        <div class="muted" style="margin-top: 8px;">
            Generate a structured analysis of your uploaded dataset including key metrics,
            trends, anomalies, and actionable business recommendations.
        </div>
    </div>""", unsafe_allow_html=True)

    report_format = st.selectbox(
        "Report Type",
        ["Complete Executive Report", "Business Insights", "Trend Analysis", "Anomaly Analysis"]
    )

    generate = st.button("✦ Generate AI Report", use_container_width=True)

    if generate:
        llm_instance = st.session_state.get("llm")
        if not llm_instance:
            st.error("Please configure your API key in the sidebar first.")
        else:
            try:
                stats = df.describe(include="all").to_string()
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

                with st.spinner("✦ InsightX is generating your executive report..."):
                    response = llm_instance.invoke(summary_prompt)
                    report = response.content

                st.session_state.latest_report = report
                st.success("Executive report generated successfully!")

            except Exception as e:
                st.error("Report generation failed. Please try again.")

    if "latest_report" in st.session_state:
        st.divider()
        st.markdown("#### 📄 Generated Report")
        st.markdown(f'<div class="panel">{st.session_state.latest_report}</div>', unsafe_allow_html=False)
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button(
                "⬇ Download Markdown",
                data=st.session_state.latest_report,
                file_name="InsightX_Executive_Report.md",
                mime="text/markdown",
                use_container_width=True
            )
        with col_dl2:
            st.download_button(
                "⬇ Download TXT",
                data=st.session_state.latest_report,
                file_name="InsightX_Report.txt",
                mime="text/plain",
                use_container_width=True
            )


# =====================================================
# 11. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <div class="footer-brand">✦ InsightX AI</div>
    <div style="font-size: 13px;">Intelligent Analytics • AI-Powered Insights • Smart Decisions</div>
    <div style="font-size: 11px; margin-top: 8px; opacity: 0.6;">
        Built with Python | Streamlit | DuckDB | Google Gemini | Plotly
    </div>
</div>
""", unsafe_allow_html=True)