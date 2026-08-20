@echo off
cd /d "%~dp0"
echo ===================================================
echo   Starting Smart Vocabulary Trainer...
echo ===================================================
if exist ".venv\Scripts\streamlit.exe" (
    start http://localhost:8501
    ".venv\Scripts\streamlit.exe" run app.py
) else (
    echo Virtual environment not found. Setting up...
    where py >nul 2>nul && (
        py -m venv .venv
    ) || (
        python -m venv .venv
    )
    call .venv\Scripts\activate
    pip install -r requirements.txt
    start http://localhost:8501
    streamlit run app.py
)
pause
