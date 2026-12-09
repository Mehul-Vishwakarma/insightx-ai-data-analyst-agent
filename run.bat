@echo off
setlocal

echo ========================================
echo  InsightX AI Data Analyst Agent
echo ========================================

cd /d "%~dp0"

:: Check for virtual environment
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo WARNING: No venv found. Using system Python.
)

:: Check dependencies
echo Checking dependencies...
python -c "import streamlit, pandas, duckdb, plotly, langchain_google_genai, dotenv" 2>nul
if %errorlevel% neq 0 (
    echo Installing dependencies from requirements.txt...
    pip install -r requirements.txt
)

:: Check API key
if exist ".env" (
    findstr /c:"GOOGLE_API_KEY=REPLACE_ME_WITH_YOUR_GEMINI_API_KEY" .env >nul 2>&1
    if %errorlevel% eq 0 (
        echo.
        echo WARNING: .env still contains the placeholder API key.
        echo Edit .env and set GOOGLE_API_KEY to your real Gemini key before using AI features.
        echo.
    )
)

echo Starting Streamlit...
echo Open http://localhost:8501 in your browser when ready.
streamlit run app.py

endlocal
