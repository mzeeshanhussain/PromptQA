# PromptQA 🤖

<div align="center">

**A comprehensive LLM Prompt Testing & Evaluation Tool with built-in LLM-as-Judge capabilities**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-00a393.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61dafb.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[Features](#-features) •
[Demo](#-demo) •
[Installation](#-installation) •
[Usage](#-usage) •
[Documentation](#-documentation) •
[Contributing](#-contributing)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage Guide](#-usage-guide)
- [API Documentation](#-api-documentation)
- [Configuration](#-configuration)
- [Development](#-development)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

**PromptQA** is an open-source web application designed to help developers, AI engineers, and prompt engineers test and evaluate LLM prompts for **consistency**, **quality**, and **performance** across multiple runs and providers.

### Why PromptQA?

- **🔍 Test Prompt Consistency**: Run the same prompt multiple times to check for output variance
- **⚖️ LLM-as-Judge Evaluation**: Automatically evaluate responses using a Master LLM with custom criteria
- **🌐 Multi-Provider Support**: Test across OpenAI, Anthropic, Google, OpenRouter, and custom endpoints
- **📊 Comprehensive Metrics**: Track response times, token usage, costs, and quality scores
- **💾 Result History**: Save and compare test results over time
- **🎨 Beautiful UI**: Modern, intuitive interface built with React and Tailwind CSS

---

## ✨ Features

### 🧪 Testing Modes

#### **Single Prompt Mode**
- Run a single prompt X times (e.g., 5 runs)
- Compare responses side-by-side
- Identify inconsistencies and variations
- Measure consistency scores

#### **Conversation Mode**
- Test multi-turn conversations
- Include conversation history
- Add system prompts and global prompts
- Simulate real-world dialogue scenarios

### 🤖 LLM Provider Support

#### **Popular Cloud APIs** (Pre-configured)
- ✅ **OpenAI** - GPT-4, GPT-4 Turbo, GPT-3.5
- ✅ **Anthropic** - Claude Sonnet 4.5, Claude Opus 4, Claude Haiku 4
- ✅ **Google** - Gemini Pro, Gemini Flash
- ✅ **Cohere** - Command R+
- ✅ **Mistral** - Mistral Large, Medium, Small

#### **Aggregator Services**
- ✅ **OpenRouter** - Access to 100+ models
- ✅ **Together.ai** - Open-source model hosting
- ✅ **Replicate** - Model playground

#### **Custom Endpoints**
- ✅ **Ollama** - Local model hosting
- ✅ **LM Studio** - Desktop LLM server
- ✅ **vLLM** - High-performance inference
- ✅ **Any OpenAI-compatible API**

### ⚡ LLM-as-Judge Evaluation (Core Feature)

#### **Three Evaluation Modes**

##### 1️⃣ **No Evaluation (Performance Only)**
- Response time metrics
- Token usage tracking
- Cost calculation
- Basic text similarity

##### 2️⃣ **Preset Criteria Evaluation**
Choose from pre-built evaluation templates:
- **Customer Service**: Empathy, professionalism, solutions, clarity
- **Content Writing**: Relevance, engagement, grammar, creativity
- **Code Review**: Correctness, quality, security, documentation
- **Technical Explanation**: Accuracy, clarity, completeness, examples

##### 3️⃣ **Custom Criteria Evaluation**
- Define your own evaluation criteria
- Assign weights to each criterion (must sum to 1.0)
- Get 0-10 scores with detailed reasoning
- View strengths and weaknesses
- See specific examples from responses

##### 4️⃣ **Expected Output Comparison** (Advanced)
- Provide an ideal/expected response
- Judge LLM compares actual responses to expected
- Scores semantic similarity, completeness, accuracy, format adherence
- Identifies missing elements and differences

### 📊 Metrics & Analytics

- **Response Metrics**: Latency, token usage, cost per run
- **Evaluation Scores**: Overall score, per-criterion scores with reasoning
- **Consistency Metrics**: Similarity between runs, response diversity
- **Aggregate Statistics**: Averages, min/max across all runs
- **Historical Trends**: Track improvements over time

### 💾 Test Case Management

- **Save Test Configurations**: Reusable test cases
- **Quick Re-runs**: Run saved tests with one click
- **Duplicate & Modify**: Clone tests for variations
- **Tagging & Search**: Organize and find tests easily
- **Version History**: Track changes to test cases

### 📈 Results & History Portal

- **Filterable Results**: By provider, model, date, score
- **Detailed View**: See all runs with full context
- **Side-by-Side Comparison**: Compare runs within a result
- **Diff Highlighting**: Visual differences between responses
- **Export Options**: JSON, CSV formats
- **Dashboard Statistics**: Success rates, avg costs, trends

---

## 🏗️ Architecture

### Tech Stack

#### **Backend**
- **Framework**: FastAPI (Python 3.9+)
- **Database**: SQLite with SQLAlchemy ORM
- **LLM Integration**: httpx for async API calls
- **Evaluation**: Built-in LLM-as-Judge prompts
- **Configuration**: JSON-based provider configuration

#### **Frontend**
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **UI Components**: Custom components with lucide-react icons
- **Charts**: Recharts
- **Notifications**: React Hot Toast

### Project Structure

```
PromptQA/
├── backend/
│   ├── api/
│   │   ├── routes/          # API endpoints
│   │   │   ├── providers.py
│   │   │   ├── test_cases.py
│   │   │   ├── test_execution.py
│   │   │   ├── results.py
│   │   │   └── evaluation.py
│   │   └── dependencies.py  # Dependency injection
│   ├── services/
│   │   ├── llm_service.py          # LLM API calls
│   │   ├── test_runner.py          # Test orchestration
│   │   ├── evaluation_service.py   # LLM-as-Judge
│   │   ├── test_case_service.py    # Test case CRUD
│   │   └── result_service.py       # Results management
│   ├── adapters/
│   │   ├── base.py                 # Base adapter
│   │   ├── openai_adapter.py
│   │   ├── anthropic_adapter.py
│   │   ├── google_adapter.py
│   │   └── generic_adapter.py
│   ├── models/
│   │   ├── database_models.py      # SQLAlchemy models
│   │   └── pydantic_models.py      # API validation models
│   ├── config/
│   │   ├── providers.json          # Provider configuration
│   │   ├── evaluation_prompts.py   # Evaluation templates
│   │   └── settings.py             # App settings
│   ├── utils/
│   │   ├── cost_calculator.py
│   │   ├── similarity.py
│   │   └── validators.py
│   ├── database.py          # Database setup
│   ├── main.py              # FastAPI app
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── common/      # Reusable components
│   │   │   ├── layout/      # Layout components
│   │   │   ├── test/        # Test configuration
│   │   │   ├── evaluation/  # Evaluation UI
│   │   │   ├── results/     # Results display
│   │   │   └── testcases/   # Test case management
│   │   ├── pages/           # Page components
│   │   ├── hooks/           # Custom React hooks
│   │   ├── services/        # API client
│   │   ├── utils/           # Utilities
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
│
├── data/
│   └── prompt_qa.db         # SQLite database
│
├── README.md
└── LICENSE
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.9+**
- **Node.js 18+** and npm
- **Git**

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/promptqa.git
cd promptqa
```

### Step 2: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your API keys (optional, can be added via UI)
nano .env
```

### Step 3: Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Verify API URL (should be http://localhost:8000)
cat .env
```

---

## ⚡ Quick Start

### Start Backend Server

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
python main.py
```

Backend will be available at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs**

### Start Frontend Development Server

```bash
cd frontend
npm run dev
```

Frontend will be available at: **http://localhost:5173**

---

## 📖 Usage Guide

### 1. Run Your First Test

1. **Navigate to Home**: Open http://localhost:5173
2. **Select Provider**: Choose OpenAI, Anthropic, or another provider
3. **Enter API Key**: Paste your API key (stored in browser only)
4. **Choose Model**: Select the LLM model (e.g., GPT-4, Claude Sonnet)
5. **Enter Prompt**: Type your test prompt
6. **Configure Runs**: Choose how many times to run (e.g., 5 runs)
7. **Run Test**: Click "Run Test" and watch results appear in real-time

### 2. Enable LLM-as-Judge Evaluation

1. **Toggle Evaluation**: Turn on "Enable Evaluation"
2. **Choose Mode**:
   - **Preset**: Select "Customer Service", "Content Writing", etc.
   - **Custom**: Define your own criteria with descriptions and weights
3. **Select Judge LLM**: Choose a powerful model like Claude Sonnet 4.5 or GPT-4
4. **Enter Judge API Key**: Provide API key for the judge model
5. **Run Test**: Responses will be automatically evaluated

### 3. View Results

- **Side-by-Side Comparison**: See all run responses together
- **Evaluation Scores**: View scores for each criterion
- **Consistency Metrics**: Check similarity between runs
- **Export**: Download results as JSON or CSV

### 4. Save as Test Case

- Click "Save as Test Case" after running a test
- Give it a name and description
- Access from "Test Cases" page for quick re-runs

---

## 📚 API Documentation

### Interactive API Docs

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### **Providers**
- `GET /api/providers` - List all available providers
- `GET /api/providers/{provider_id}/models` - Get models for a provider

#### **Test Execution**
- `POST /api/tests/run` - Run an ad-hoc test
- `POST /api/tests/run/{test_case_id}` - Run a saved test case
- `GET /api/tests/{test_id}/status` - Get test execution status

#### **Test Cases**
- `GET /api/test-cases` - List test cases (with pagination)
- `POST /api/test-cases` - Create new test case
- `PUT /api/test-cases/{id}` - Update test case
- `DELETE /api/test-cases/{id}` - Delete test case

#### **Results**
- `GET /api/results` - List results (with filters)
- `GET /api/results/{result_id}` - Get specific result
- `POST /api/results/{result_id}/export` - Export result
- `GET /api/results/statistics` - Get aggregate statistics

#### **Evaluation**
- `GET /api/evaluation/presets` - Get preset criteria templates
- `POST /api/evaluation/validate` - Validate evaluation config

---

## ⚙️ Configuration

### Provider Configuration

Edit `backend/config/providers.json` to add custom providers:

```json
{
  "providers": {
    "custom_provider": {
      "name": "My Custom Provider",
      "base_url": "https://api.example.com/v1/chat/completions",
      "auth_type": "bearer",
      "auth_header": "Authorization",
      "default_model": "my-model",
      "request_format": "openai",
      "models": [
        {
          "id": "my-model",
          "name": "My Model",
          "context_window": 8192,
          "cost_per_1k_input": 0.01,
          "cost_per_1k_output": 0.02
        }
      ]
    }
  }
}
```

### Environment Variables

#### Backend (.env)
```bash
# Database
DATABASE_URL=sqlite:///./data/prompt_qa.db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=True

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Optional: Default API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AI...
```

#### Frontend (.env)
```bash
VITE_API_URL=http://localhost:8000
```

---

## 🛠️ Development

### Backend Development

```bash
cd backend
source venv/bin/activate

# Run with auto-reload
python main.py

# Or use uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Code Quality

```bash
# Backend linting (optional)
pip install flake8 black
black backend/
flake8 backend/

# Frontend linting
cd frontend
npm run lint
```

---

## 🚢 Deployment

### Docker Deployment (Recommended)

```bash
# Build and run with Docker Compose
docker-compose up -d

# Access application at http://localhost:8000
```

### Manual Deployment

#### Backend (Production)

```bash
# Install production dependencies
pip install -r requirements.txt

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

#### Frontend (Production)

```bash
# Build production bundle
npm run build

# Serve with a static file server (e.g., nginx, serve)
npx serve -s dist -l 5173
```

### Environment-Specific Settings

- Set `API_RELOAD=False` in production
- Use PostgreSQL instead of SQLite for production
- Configure proper CORS origins
- Set up SSL/TLS certificates
- Enable logging and monitoring

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**
4. **Commit**: `git commit -m 'Add amazing feature'`
5. **Push**: `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### Development Guidelines

- Follow existing code style
- Add tests for new features
- Update documentation
- Keep commits atomic and descriptive

---

## 📝 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **React** - UI library
- **Tailwind CSS** - Utility-first CSS framework
- **OpenAI, Anthropic, Google** - LLM API providers
- **SQLAlchemy** - SQL toolkit
- **All contributors** who help improve this project

---

## 📧 Contact

**Project Maintainer**: [Your Name]
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)

---

## 🌟 Star History

If you find this project useful, please consider giving it a ⭐ on GitHub!

---

<div align="center">

**Built with ❤️ by the PromptQA Team**

</div>
