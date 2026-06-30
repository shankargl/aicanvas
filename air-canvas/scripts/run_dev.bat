@echo off
REM Air Canvas — Development Server
echo ^> Activating virtual environment...
call venv\Scripts\activate.bat

echo ^> Starting Air Canvas server at http://localhost:8000
echo.
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

pause
