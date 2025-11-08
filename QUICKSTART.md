# PromptQA - Quick Start Guide 🚀

Get PromptQA up and running in **5 minutes**!

## Prerequisites

- Python 3.9 or higher
- Node.js 18 or higher
- API key from at least one LLM provider (OpenAI, Anthropic, Google, etc.)

## Installation

### 1. Clone and Setup Backend (2 minutes)

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Add default API keys to .env
echo "OPENAI_API_KEY=your_key_here" > .env
echo "ANTHROPIC_API_KEY=your_key_here" >> .env
```

### 2. Setup Frontend (1 minute)

```bash
cd frontend

# Install dependencies
npm install

# Configure API URL
echo "VITE_API_URL=http://localhost:8000" > .env
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd backend
source venv/bin/activate
python main.py
```

✅ Backend running at: **http://localhost:8000**
📚 API docs at: **http://localhost:8000/docs**

### Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

✅ Frontend running at: **http://localhost:5173**

## Your First Test

1. **Open Browser**: Go to http://localhost:5173

2. **Select Provider**:
   - Choose "OpenAI" or "Anthropic"
   - Enter your API key
   - Select a model (e.g., GPT-4 or Claude Sonnet 4.5)

3. **Configure Test**:
   - Test Type: Single Prompt
   - System Prompt: "You are a helpful assistant."
   - User Prompt: "Write a haiku about programming."
   - Number of Runs: 3

4. **Enable Evaluation** (Optional but Recommended):
   - Toggle "Enable Evaluation"
   - Choose "Preset: Content Writing"
   - Select a Judge model (can be same or different provider)
   - Enter Judge API key

5. **Run Test**: Click "Run Test" button

6. **View Results**:
   - See all 3 responses side-by-side
   - Check evaluation scores (if enabled)
   - View consistency metrics
   - Compare differences

## Next Steps

### Save Your Test
Click "Save as Test Case" to reuse this configuration later.

### View History
Go to "Results" page to see all past test runs with filtering and search.

### Try Advanced Features
- **Conversation Mode**: Test multi-turn dialogues
- **Custom Criteria**: Define your own evaluation criteria
- **Expected Output**: Compare against an ideal response
- **Multiple Providers**: Test same prompt across different models

## Troubleshooting

### Backend won't start
```bash
# Make sure you're in the backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### Frontend won't start
```bash
# Make sure you're in the frontend directory
cd frontend

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database errors
```bash
# Delete and recreate database
rm data/prompt_qa.db
python main.py  # Database will be auto-created
```

### API key issues
- API keys are stored in browser localStorage (not sent to backend by default)
- You can set default keys in `backend/.env` for convenience
- Each test can use a different API key

## Common Issues

**Port already in use?**
```bash
# Change backend port
export PORT=8001
python main.py

# Change frontend port
npm run dev -- --port 3000
```

**CORS errors?**
- Make sure both frontend and backend are running
- Check CORS_ORIGINS in backend/.env includes your frontend URL

**API calls failing?**
- Verify API keys are valid
- Check network connection
- Look at browser console for error details
- Check backend logs for detailed error messages

## Getting Help

- **Documentation**: See main [README.md](README.md)
- **API Docs**: http://localhost:8000/docs
- **Issues**: [GitHub Issues](https://github.com/yourusername/promptqa/issues)

## What's Next?

- Read the full [README.md](README.md) for detailed features
- Explore the [API Documentation](http://localhost:8000/docs)
- Check out `backend/config/providers.json` to add custom providers
- Star the repo if you find it useful! ⭐

---

**Happy Testing! 🎉**
