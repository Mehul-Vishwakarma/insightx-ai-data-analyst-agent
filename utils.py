"""Pure, Streamlit-free helpers for InsightX.

Everything in this module is intentionally free of Streamlit imports so it
can be unit-tested directly (see tests/) and reused outside the UI.
Session-bound helpers (rate limiting, security-event logging) stay in app.py.
"""

import hashlib
import re
from pathlib import Path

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
    "restore", "bulk", "openrowset", "opendatasource",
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

    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(dotenv_path=env_path, encoding=env_encoding, override=False)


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


def validate_sql_query(query: str, on_reject=None) -> tuple[bool, str]:
    """Validate SQL query for safety with enhanced checks.

    ``on_reject`` is an optional callable ``(event_type, details)`` invoked
    on rejection (the app passes its session security-event logger).
    """
    if not query or not query.strip():
        return False, "Query cannot be empty."

    if len(query) > MAX_SQL_QUERY_LENGTH:
        return False, f"Query too long. Max {MAX_SQL_QUERY_LENGTH} characters."

    def reject(event_type: str, details: str, message: str):
        if on_reject is not None:
            on_reject(event_type, details)
        return False, message

    query_clean = query.strip().rstrip(";").strip()
    query_lower = query_clean.lower()

    # Check prefix
    if not query_lower.startswith(ALLOWED_SQL_PREFIXES):
        return reject(
            "sql_injection_attempt",
            f"Non-SELECT/WITH prefix: {query_clean[:100]}",
            "Only SELECT and WITH queries are allowed for security.",
        )

    # Check for dangerous keywords
    for keyword in DANGEROUS_SQL_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, query_lower):
            return reject(
                "sql_injection_attempt",
                f"Dangerous keyword: {keyword}",
                f"SQL keyword '{keyword.upper()}' is not allowed.",
            )

    # Block multiple statements
    if query_clean.endswith(";"):
        has_internal_semicolon = ";" in query_clean[:-1]
    else:
        has_internal_semicolon = ";" in query_clean

    if has_internal_semicolon:
        return reject(
            "sql_injection_attempt",
            "Multiple SQL statements are not allowed.",
            "Multiple SQL statements are not allowed.",
        )

    # Block comments that could hide malicious SQL
    if "--" in query_lower or "/*" in query_lower:
        return reject(
            "sql_injection_attempt",
            "SQL comment detected",
            "SQL comments are not allowed.",
        )

    return True, ""


def detect_prompt_injection(text: str) -> tuple[bool, str]:
    """Detect potential prompt injection attempts."""
    text_lower = text.lower()
    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            return True, "Potential prompt injection detected. Please rephrase your question."
    return False, ""


def validate_file_upload(uploaded) -> tuple[bool, str]:
    """Validate uploaded file for security."""
    if not uploaded:
        return False, "No file uploaded."

    # Check file extension
    file_ext = Path(uploaded.name).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"File type '{file_ext}' not allowed. Only CSV and XLSX files are permitted."

    # Check file size
    if uploaded.size > MAX_FILE_SIZE_BYTES:
        return False, f"File too large. Max size: {MAX_FILE_SIZE_MB} MB."

    # Check for suspicious filenames
    suspicious_patterns = [r"\.\./", r"~/", r"/etc/", r"C:\\", r"\.php", r"\.sh", r"\.exe"]
    for pattern in suspicious_patterns:
        if re.search(pattern, uploaded.name, re.IGNORECASE):
            return False, "Filename contains suspicious characters."

    return True, ""
