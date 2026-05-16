#!/bin/bash

echo "🚀 Setting up Research Intelligence Agent..."
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3.11+ is required but not installed."
    exit 1
fi

# Check for Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 18+ is required but not installed."
    exit 1
fi

# Setup Backend
echo "📦 Setting up backend..."
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Creating .env file from .env.example"
    cp .env.example .env
    echo "📝 Make sure Ollama is installed and running:"
    echo "   - Install: https://ollama.com/"
    echo "   - Pull model: ollama pull qwen3.5:9b"
    echo "   - Run server: ollama serve"
    echo ""
fi

cd ..

# Setup Frontend
echo "📦 Setting up frontend..."
cd frontend

# Install dependencies
npm install

# Check if .env.local exists
if [ ! -f .env.local ]; then
    echo "⚠️  Creating .env.local from .env.local.example"
    cp .env.local.example .env.local
fi

cd ..

echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Add your API keys to backend/.env"
echo "2. Start the backend: cd backend && source venv/bin/activate && python main.py"
echo "3. In another terminal, start the frontend: cd frontend && npm run dev"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "Happy researching! 🔍"
