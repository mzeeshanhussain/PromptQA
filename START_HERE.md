# PromptQA - Quick Start 🚀

## Prerequisites
- Python 3.9+
- Node.js 18+
- API keys from LLM providers (OpenAI, Anthropic, Google, etc.)

## Setup & Run

### Backend Setup (First Time Only)

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Frontend Setup (First Time Only)

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env
```

## Running the Application

### Terminal 1: Start Backend

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
python main.py
```

**OR use the startup script:**

```bash
cd backend
./start.sh
```

✅ Backend will start at: **http://localhost:8000**
📚 API Docs: **http://localhost:8000/docs**

### Terminal 2: Start Frontend

```bash
cd frontend
npm run dev
```

✅ Frontend will start at: **http://localhost:5173**

## First Test

1. Open **http://localhost:5173** in your browser
2. Select a provider (e.g., OpenAI or Anthropic)
3. Enter your API key
4. Choose a model
5. Enter a prompt
6. Set number of runs (e.g., 3)
7. Click "Run Test"

## Troubleshooting

### Backend won't start - "No module named 'fastapi'"

Make sure you activated the virtual environment:
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Backend won't start - "ModuleNotFoundError: No module named 'backend'"

This is fixed! Just run from the backend directory:
```bash
cd backend
source venv/bin/activate
python main.py
```

### Port already in use

Change the port in backend/main.py or kill the process:
```bash
# Find process
lsof -ti:8000

# Kill it
kill -9 $(lsof -ti:8000)
```

### Frontend won't connect to backend

Make sure:
1. Backend is running (check http://localhost:8000/health)
2. Frontend .env has correct API_URL: `VITE_API_URL=http://localhost:8000`
3. Both are running on localhost (not 127.0.0.1 vs localhost mismatch)

## Next Steps

- Read full [README.md](README.md)
- Check [QUICKSTART.md](QUICKSTART.md) for detailed guide
- View API docs at http://localhost:8000/docs
- Explore the test interface at http://localhost:5173

---

**Need help?** Check the full documentation in README.md or open an issue on GitHub.
