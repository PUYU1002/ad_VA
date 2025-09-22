@echo off
echo Installing Python dependencies...
cd backend
pip install -r requirements.txt
echo Starting FastAPI backend...
python main.py
pause


