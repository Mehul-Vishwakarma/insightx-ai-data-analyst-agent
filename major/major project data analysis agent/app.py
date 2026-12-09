import io
import os
import re
import time
import hashlib
from pathlib import Path
import streamlit as st
import pandas as pd
import duckdb
import plotly.express as px

from dotenv import load_dotenv

# LangChain Google Generative AI (Gemini) - Groq provider disabled
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.agents import create_pandas_dataframe_agent

# =====================================================
# 1. CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"


def load_project_env(env_path: Path) -> None:
    """
    Load .env safely when it was saved as UTF-8, UTF-8 with BOM,
    or UTF-16 (the latter commonly starts with FF FE or FE FF).
    """
    if not env_path.exists():
        return

    with env_path.open("rb") as env_file:
        header = env_file.read(4)

    if header.startswith((b"\xff\xfe", b"\xfe\xff")):
        env_encoding = "utf-16"
    elif header.startswith(b"\xef\xbb\xbf"):
        env_encoding = "utf-8-sig"
    else:
        env_encoding = "utf-8"

    load_dotenv(dotenv_path=env_path, encoding=env_encoding, override=False)


load_project_env(ENV_FILE)

st.set_page_config(
    page_title="InsightX | AI Data Analyst",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. SECURITY CONFIGURATION
# =====================================================

# --- File Upload Limits ---
MAX_FILE_SIZE_MB = 50
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

# --- SQL Security ---
ALLOWED_SQL_PREFIXES = ("select", "with")

DANGEROUS_SQL_KEYWORDS = [
    "drop", "delete", "insert", "update", "alter", "create",
    "truncate", "replace", "attach", "detach", "pragma",
    "copy", "export", "import", "load", "unload",
    "execute", "exec", "xp_", "sp_", "shutdown", "backup",
    "restore", "bulk", "openrowset", "opendatasource"
]

MAX_SQL_RESULT_ROWS = 10000
MAX_SQL_QUERY_LENGTH = 5000

# --- AI / Rate Limiting ---
MAX_CHAT_HISTORY = 100
MAX_QUESTION_LENGTH = 2000
RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 30  # per minute per session

# --- Dangerous prompt injection patterns ---
PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"ignore\s+all\s+prior\s+instructions",
    r"disregard\s+system\s+prompt",
    r"you\s+are\s+now\s+a",
    r"jailbreak",
    r"DAN\s+mode",
    r"do\s+anything\s+now",
    r"system\s*:\s*you\s+are",
    r"admin\s+override",
    r"sudo\s+",
    r"rm\s+-rf",
    r"/etc/passwd",
    r"/etc/shadow",
    r"\.\./",
    r"os\.system",
    r"subprocess",
    r"eval\s*\(",
    r"exec\s*\(",
    r"__import__",
    r"open\s*\(",
]

# --- Session State Keys ---
SESSION_API_KEY_MASKED = "api_key_masked"
SESSION_API_KEY_HASH = "api_key_hash"
SESSION_RATE_LIMIT = "rate_limit"
SESSION_SECURITY_EVENTS = "security_events"
SESSION_LAST_CLEAR = "last_clear"


def mask_api_key(key: str) -> str:
    """Mask API key for display - show only last 4 chars."""
    if not key or len(key) < 8:
        return "****"
    return "****" + key[-4:]


def hash_api_key(key: str) -> str:
    """Hash API key for session comparison (never store plaintext)."""
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def sanitize_error_message(error: Exception) -> str:
    """Sanitize error messages to avoid leaking system details."""
    msg = str(error)
    # Remove file paths
    msg = re.sub(r'[A-Za-z]:\\[^\s]*', '[path]', msg)
    msg = re.sub(r'/[^\s]*', '[path]', msg)
    # Remove API keys and tokens
    msg = re.sub(r'gsk_[a-zA-Z0-9]+', '[REDACTED]', msg)
    msg = re.sub(r'sk-[a-zA-Z0-9]+', '[REDACTED]', msg)
    msg = re.sub(r'AIza[a-zA-Z0-9_\-]+', '[REDACTED]', msg)
    msg = re.sub(r'google_api_key[^,)]*', 'google_api_key=[REDACTED]', msg, flags=re.IGNORECASE)
    return msg[:200]


def validate_api_key(key: str, provider: str = "gemini") -> bool:
    """Validate API key format."""
    if not key or not key.strip():
        return False
    key = key.strip()
    if provider == "groq":
        return key.startswith("gsk_") and len(key) >= 20
    else:  # gemini
        return key.startswith("AIza") and len(key) >= 20


def format_bytes(num: int) -> str:
    """Human-readable file size."""
    for unit in ["B", "KB", "MB", "GB"]:
        if abs(num) < 1024.0:
            return f"{num:,.2f} {unit}"
        num /= 1024.0
    return f"{num:,.2f} TB"


def log_security_event(event_type: str, details: str):
    """Log security events for audit trail."""
    if SESSION_SECURITY_EVENTS not in st.session_state:
        st.session_state[SESSION_SECURITY_EVENTS] = []

    event = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "type": event_type,
        "details": details[:200],
    }
    st.session_state[SESSION_SECURITY_EVENTS].append(event)

    # Keep only last 50 events
    if len(st.session_state[SESSION_SECURITY_EVENTS]) > 50:
        st.session_state[SESSION_SECURITY_EVENTS] = (
            st.session_state[SESSION_SECURITY_EVENTS][-50:]
        )


def check_rate_limit() -> tuple[bool, str]:
    """Check if user has exceeded rate limit."""
    now = time.time()
    window = RATE_LIMIT_WINDOW_SECONDS

    if SESSION_RATE_LIMIT not in st.session_state:
        st.session_state[SESSION_RATE_LIMIT] = []

    # Clean old entries outside the window
    st.session_state[SESSION_RATE_LIMIT] = [
        t for t in st.session_state[SESSION_RATE_LIMIT]
        if now - t < window
    ]

    if len(st.session_state[SESSION_RATE_LIMIT]) >= RATE_LIMIT_MAX_REQUESTS:
        log_security_event("rate_limit_exceeded", f"Requests in {window}s window")
        return False, f"Rate limit exceeded. Max {RATE_LIMIT_MAX_REQUESTS} requests per {window}s. Please wait."

    st.session_state[SESSION_RATE_LIMIT].append(now)
    return True, ""


def validate_sql_query(query: str) -> tuple[bool, str]:
    """Validate SQL query for safety with enhanced checks."""
    if not query or not query.strip():
        return False, "Query cannot be empty."

    if len(query) > MAX_SQL_QUERY_LENGTH:
        return False, f"Query too long. Max {MAX_SQL_QUERY_LENGTH} characters."

    query_clean = query.strip().rstrip(";").strip()
    query_lower = query_clean.lower()

    # Check prefix
    if not query_lower.startswith(ALLOWED_SQL_PREFIXES):
        log_security_event("sql_injection_attempt", f"Non-SELECT/WITH prefix: {query_clean[:100]}")
        return False, "Only SELECT and WITH queries are allowed for security."

    # Check for dangerous keywords
    for keyword in DANGEROUS_SQL_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, query_lower):
            log_security_event("sql_injection_attempt", f"Dangerous keyword: {keyword}")
            return False, f"SQL keyword '{keyword.upper()}' is not allowed."

    # Block multiple statements
    if query_clean.endswith(";"):
        has_internal_semicolon = ";" in query_clean[:-1]
    else:
        has_internal_semicolon = ";" in query_clean

    if has_internal_semicolon:
        return False, "Multiple SQL statements are not allowed."

    # Block comments that could hide malicious SQL
    if "--" in query_lower or "/*" in query_lower:
        log_security_event("sql_injection_attempt", "SQL comment detected")
        return False, "SQL comments are not allowed."

    return True, ""


def detect_prompt_injection(text: str) -> tuple[bool, str]:
    """Detect potential prompt injection attempts."""
    text_lower = text.lower()
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            log_security_event("prompt_injection_attempt", f"Pattern matched: {pattern}")
            return True, "Potential prompt injection detected. Please rephrase your question."
    return False, ""


def validate_file_upload(uploaded) -> tuple[bool, str]:
    """Validate uploaded file for security."""
    if not uploaded:
        return False, "No file uploaded."

    # Check file extension
    file_ext = Path(uploaded.name).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        log_security_event("invalid_file_upload", f"Extension: {file_ext}")
        return False, f"File type '{file_ext}' not allowed. Only CSV and XLSX files are permitted."

    # Check file size
    if uploaded.size > MAX_FILE_SIZE_BYTES:
        log_security_event("oversized_file_upload", f"Size: {uploaded.size} bytes")
        return False, f"File too large. Max size: {MAX_FILE_SIZE_MB} MB."

    # Check for suspicious filenames
    suspicious_patterns = [r"\.\./", r"~/", r"/etc/", r"C:\\", r"\.php", r"\.sh", r"\.exe"]
    for pattern in suspicious_patterns:
        if re.search(pattern, uploaded.name, re.IGNORECASE):
            log_security_event("suspicious_filename", uploaded.name)
            return False, "Filename contains suspicious characters."

    return True, ""


def initialize_chat():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "df_loaded" not in st.session_state:
        st.session_state.df_loaded = False
    if "current_df_name" not in st.session_state:
        st.session_state.current_df_name = None
    if SESSION_SECURITY_EVENTS not in st.session_state:
        st.session_state[SESSION_SECURITY_EVENTS] = []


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

    # AI Provider selection (Gemini only — the Groq branch was dead code)
    ai_provider = st.selectbox(
        "AI Provider",
        ["Gemini (Google)"],
        index=0,
        key="ai_provider"
    )
    provider_key = "gemini"
    key_label = "Gemini / Google API Key"
    key_placeholder = "AIza..."

# Detect provider change and reset AI state
    previous_provider = st.session_state.get("previous_ai_provider")
    if previous_provider and previous_provider != ai_provider:
        st.session_state.pop("agent", None)
        st.session_state.pop("llm", None)
        st.session_state.pop("api_key", None)
        st.session_state.pop(SESSION_API_KEY_MASKED, None)
        st.session_state.pop(SESSION_API_KEY_HASH, None)
    st.session_state.previous_ai_provider = ai_provider

    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets.get("GOOGLE_API_KEY") or st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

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
                # Never store the plaintext key in session state — masked + hash only.
                # The widget returns the entered key on every rerun, so AI init below
                # can use the local `api_key` variable directly.
                st.session_state[SESSION_API_KEY_MASKED] = mask_api_key(api_key)
                st.session_state[SESSION_API_KEY_HASH] = hash_api_key(api_key)
            else:
                st.session_state.pop("api_key", None)
                st.markdown(f'<div class="security-badge security-warning">✗ Invalid format ({provider_key})</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="security-badge security-safe">✓ From environment</div>', unsafe_allow_html=True)
        st.session_state[SESSION_API_KEY_MASKED] = mask_api_key(api_key)
        st.session_state[SESSION_API_KEY_HASH] = hash_api_key(api_key)

    # Show masked key if available
    if st.session_state.get(SESSION_API_KEY_MASKED):
        st.markdown(
            f'<div class="muted" style="font-size: 11px;">Active key: {st.session_state[SESSION_API_KEY_MASKED]}</div>',
            unsafe_allow_html=True
        )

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
        st.session_state.pop("latest_report", None)
        st.rerun()

    if st.button("🔒 Clear All Session Data", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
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
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">SANITIZED</span>
            <span class="muted">Error messages</span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">RATE-LIMITED</span>
            <span class="muted">API requests</span>
        </div>
        <div style="display: flex; align-items: center; gap: 8px; font-size: 12px;">
            <span class="security-badge security-safe" style="font-size: 10px;">MASKED</span>
            <span class="muted">API key storage</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Security events log (if any)
    events = st.session_state.get(SESSION_SECURITY_EVENTS, [])
    if events:
        st.markdown("### 🚨 Security Events")
        for event in events[-5:]:
            st.markdown(
                f'<div class="muted" style="font-size: 11px; color: #fb923c;">'
                f'[{event["timestamp"]}] {event["type"]}: {event["details"]}'
                f'</div>',
                unsafe_allow_html=True
            )

    st.markdown("""<div style="color:#64748b;font-size:11px;text-align:center;margin-top:16px;">
        InsightX v2.1.0<br>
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
    help=f"Upload a CSV or XLSX file (max {MAX_FILE_SIZE_MB} MB) to begin analysis.",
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

# Validate file upload
is_valid, error_msg = validate_file_upload(uploaded)
if not is_valid:
    st.error(error_msg)
    st.stop()

# Reset state if new file uploaded
reset_state_on_new_upload(uploaded.name)

# =====================================================
# 7. READ DATASET
# =====================================================

try:
    if uploaded.name.lower().endswith(".csv"):
        # Try common CSV encodings. utf-8-sig also handles UTF-8 files with a BOM.
        csv_bytes = uploaded.getvalue()
        try:
            df = pd.read_csv(io.BytesIO(csv_bytes), encoding="utf-8-sig")
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(io.BytesIO(csv_bytes), encoding="cp1252")
            except UnicodeDecodeError:
                df = pd.read_csv(io.BytesIO(csv_bytes), encoding="latin-1")
    else:
        df = pd.read_excel(uploaded)

    if df.empty:
        st.warning("Your uploaded dataset is empty.")
        st.stop()

    # Limit dataframe size to prevent memory exhaustion
    MAX_ROWS = 100000
    MAX_COLUMNS = 500
    if len(df) > MAX_ROWS:
        st.warning(f"Dataset truncated to {MAX_ROWS:,} rows for performance.")
        df = df.head(MAX_ROWS)
    if len(df.columns) > MAX_COLUMNS:
        st.warning(f"Dataset truncated to {MAX_COLUMNS} columns for performance.")
        df = df.iloc[:, :MAX_COLUMNS]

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
    f'<span style="color: #34d399;">🟢 Loaded securely</span>'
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

# API key was already resolved in the sidebar (env / secrets / text input)
# and is deliberately never copied into st.session_state in plaintext.
ai_provider = provider_key

if api_key:
    if validate_api_key(api_key, ai_provider):
        try:
            llm = ChatGoogleGenerativeAI(
                google_api_key=api_key,
                model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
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
        # Rate limit check
        rate_ok, rate_msg = check_rate_limit()
        if not rate_ok:
            st.error(rate_msg)
        else:
            # Prompt injection detection
            injection_ok, injection_msg = detect_prompt_injection(question)
            if not injection_ok:
                st.error(injection_msg)
            elif len(question) > MAX_QUESTION_LENGTH:
                st.error(f"Question too long. Max {MAX_QUESTION_LENGTH} characters.")
            else:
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
                                    st.session_state.chat_history = (
                                        st.session_state.chat_history[-MAX_CHAT_HISTORY:]
                                    )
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
        theme_label = st.selectbox("Chart Theme", ["Plotly Dark", "Default", "Presentation"], key="chart_theme")
    theme_map = {"Plotly Dark": "plotly_dark", "Default": "plotly", "Presentation": "plotly_white"}
    chart_template = theme_map.get(theme_label, "plotly_dark")

    available_columns = df.columns.tolist()

    if chart_type == "Histogram":
        col = st.selectbox("Select numeric column", numeric_columns, key="hist_col") if numeric_columns else None
        if col:
            fig = px.histogram(df, x=col, title=f"Distribution of {col}", template=chart_template, color_discrete_sequence=["#818cf8"])
            fig.update_layout(bargap=0.12)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numeric columns available.")

    elif chart_type == "Bar Chart":
        col = st.selectbox("Select column", available_columns, key="bar_col")
        top_n = st.slider("Number of categories", min_value=5, max_value=30, value=10)
        counts = df[col].astype(str).value_counts().head(top_n)
        fig = px.bar(x=counts.index, y=counts.values, title=f"Top Categories - {col}",
                     labels={"x": col, "y": "Count"}, template=chart_template,
                     color=counts.values, color_continuous_scale="Purples")
        st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "Line Chart":
        if numeric_columns:
            col = st.selectbox("Select numeric column", numeric_columns, key="line_col")
            fig = px.line(df, y=col, title=f"Trend Analysis - {col}", template=chart_template, markers=True)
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
            fig = px.scatter(df, x=x, y=y, title=f"{x} vs {y}", template=chart_template, color_discrete_sequence=["#a78bfa"])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("At least two numeric columns are required.")

    elif chart_type == "Box Plot":
        if numeric_columns:
            col = st.selectbox("Select numeric column", numeric_columns, key="box_col")
            fig = px.box(df, y=col, title=f"Outlier Analysis - {col}", template=chart_template, points="outliers")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numeric columns available.")

    elif chart_type == "Pie Chart":
        if categorical_columns:
            col = st.selectbox("Select category", categorical_columns, key="pie_col")
            counts = df[col].astype(str).value_counts().head(10)
            fig = px.pie(names=counts.index, values=counts.values, title=f"Category Distribution - {col}",
                         template=chart_template, hole=0.45)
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
            Table name: <b>data</b> &nbsp;|&nbsp; Engine: DuckDB &nbsp;|&nbsp; Max results: 10,000 rows &nbsp;|&nbsp; Max query: 5,000 chars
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

    st.info("🔒 Privacy: generating a report sends dataset shape, column names, descriptive statistics and the first 10 rows to Google Gemini. Do not use with confidential or personal data unless authorized.", icon="🔒")

    generate = st.button("✦ Generate AI Report", use_container_width=True)

    if generate:
        # Rate limit check
        rate_ok, rate_msg = check_rate_limit()
        if not rate_ok:
            st.error(rate_msg)
        else:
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