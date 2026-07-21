@echo off
echo Starting RemoveBG BiRefNet...
start "RemoveBG API" cmd /k "cd /d %~dp0backend && .venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
start "RemoveBG UI" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Backend: http://127.0.0.1:8000/docs
echo Frontend: http://127.0.0.1:5173
