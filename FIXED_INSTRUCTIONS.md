# ✅ IMPORT ISSUE FIXED - How to Run PromptQA

## What Was Fixed

The import errors (`ModuleNotFoundError: No module named 'backend'`) have been resolved!

**Changes made:**
- ✅ Fixed all Python imports to use relative imports
- ✅ Updated `main.py` to work when run from the `backend` directory
- ✅ Fixed imports in all 17 affected files

## How to Run (Step by Step)

### 1. Backend Setup (First Time Only)

```bash
cd /Users/zeeshan_1/Documents/PromptQA/backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# You should see (venv) in your prompt now

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the Backend

```bash
# Make sure you're in the backend directory
cd /Users/zeeshan_1/Documents/PromptQA/backend

# Activate virtual environment if not already active
source venv/bin/activate

# Run the server
python main.py
```

**Expected output:**
```
Starting PromptQA API Server...
Database initialized successfully
Database connection verified
Application startup complete
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

✅ **Backend is now running at http://localhost:8000**
📚 **API docs at http://localhost:8000/docs**

### 3. Start the Frontend (New Terminal)

```bash
# Open a NEW terminal window
cd /Users/zeeshan_1/Documents/PromptQA/frontend

# First time only: Install dependencies
npm install

# Create .env file (first time only)
echo "VITE_API_URL=http://localhost:8000" > .env

# Start dev server
npm run dev
```

**Expected output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

✅ **Frontend is now running at http://localhost:5173**

### 4. Test the Application

1. Open **http://localhost:5173** in your browser
2. You should see the PromptQA interface
3. Click around to verify it works

## Quick Reference Commands

### Start Backend (Daily Use)
```bash
cd backend
source venv/bin/activate
python main.py
```

### Start Frontend (Daily Use)
```bash
cd frontend
npm run dev
```

### Stop Servers
- Press `CTRL+C` in each terminal window

## Troubleshooting

### Still getting "No module named 'fastapi'"?

Make sure the virtual environment is activated:
```bash
cd backend
source venv/bin/activate  # You should see (venv) in prompt
pip install -r requirements.txt
python main.py
```

### Backend starts but returns errors?

Check if all dependencies installed:
```bash
cd backend
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### Frontend can't connect to backend?

1. Check backend is running: http://localhost:8000/health
2. Check .env file exists in frontend directory
3. Verify .env contains: `VITE_API_URL=http://localhost:8000`

### Port 8000 already in use?

Kill the existing process:
```bash
lsof -ti:8000 | xargs kill -9
```

Or change the port in `backend/main.py` line 310-311:
```python
port = int(os.getenv("PORT", "8001"))  # Change to 8001 or any free port
```

## Using the Startup Scripts

I've also created a helper script:

```bash
cd backend
./start.sh  # This handles activation and startup automatically
```

## Verify Everything Works

### Test Backend
Open http://localhost:8000/docs in your browser - you should see the API documentation.

### Test Frontend
Open http://localhost:5173 - you should see the PromptQA UI.

### Test Integration
1. In the UI, select "OpenAI" or "Anthropic"
2. Enter an API key (get one from platform.openai.com or console.anthropic.com)
3. Choose a model
4. Enter a test prompt: "Write a haiku about coding"
5. Set runs to 3
6. Click "Run Test"
7. You should see 3 responses appear!

## Summary

✅ **The import issue is fixed**
✅ **Backend runs with: `cd backend && source venv/bin/activate && python main.py`**
✅ **Frontend runs with: `cd frontend && npm run dev`**
✅ **Everything should work now!**

---

## Still Having Issues?

If you're still experiencing problems:

1. **Check Python version**: `python3 --version` (should be 3.9+)
2. **Check Node version**: `node --version` (should be 18+)
3. **Reinstall dependencies**:
   ```bash
   # Backend
   cd backend
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

   # Frontend
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   ```

4. **Check the logs**: Look at the terminal output for specific error messages

---

**You're all set! Enjoy testing your LLM prompts! 🚀**
