@echo off
echo 🚀 Setting up Research Intelligence Agent...
echo.

REM Check for Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 3.11+ is required but not installed.
    exit /b 1
)

REM Check for Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js 18+ is required but not installed.
    exit /b 1
)

REM Setup Backend
echo 📦 Setting up backend...
cd backend

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
pip install -q -r requirements.txt

REM Check if .env exists
if not exist .env (
    echo ⚠️  Creating .env file from .env.example
    copy .env.example .env
    echo 📝 Make sure Ollama is installed and running:
    echo    - Install: https://ollama.com/
    echo    - Pull model: ollama pull qwen3.5:9b
    echo    - Run server: ollama serve
    echo.
)

cd ..

REM Setup Frontend
echo 📦 Setting up frontend...
cd frontend

REM Install dependencies
call npm install

REM Check if .env.local exists
if not exist .env.local (
    echo ⚠️  Creating .env.local from .env.local.example
    copy .env.local.example .env.local
)

cd ..

echo ✅ Setup complete!
echo.
echo 📋 Next steps:
echo 1. Add your API keys to backend\.env
echo 2. Start the backend: cd backend ^&^& venv\Scripts\activate ^&^& python main.py
echo 3. In another terminal, start the frontend: cd frontend ^&^& npm run dev
echo 4. Open http://localhost:3000 in your browser
echo.
echo Happy researching! 🔍

pause
