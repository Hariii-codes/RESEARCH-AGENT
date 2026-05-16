# Quick Start Guide

Get the Research Intelligence Agent running in 5 minutes!

## Prerequisites
- Python 3.11+
- Node.js 18+
- Ollama installed ([Download here](https://ollama.com/))

## Automated Setup (Linux/Mac)

```bash
cd research-agent
./setup.sh
```

## Automated Setup (Windows)

```cmd
cd research-agent
setup.bat
```

## Manual Setup

### Backend (Terminal 1)

```bash
# First, make sure Ollama is running
ollama serve
# In another terminal, continue with backend setup
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

### Frontend (Terminal 2)

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Access the App

Open [http://localhost:3000](http://localhost:3000)

## Try It Out

Enter a research question like:
- "What are the latest developments in quantum computing?"
- "How does CRISPR gene editing work?"
- "What is the current state of AI regulation?"

Watch the agents execute in real-time and get a comprehensive report with citations!

## Troubleshooting

**Backend won't start?**
- Ensure Ollama is running: `ollama serve`
- Make sure model is pulled: `ollama pull qwen2.5:7b`
- Ensure virtual environment is activated

**Frontend can't connect?**
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_BACKEND_URL` in `frontend/.env.local`

**Search returns no results?**
- Check internet connection
- DuckDuckGo may be temporarily unavailable

## Need Help?

See the full [README.md](README.md) for detailed documentation.
