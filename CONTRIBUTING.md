# Contributing to PromptQA 🤝

First off, thank you for considering contributing to PromptQA! It's people like you that make PromptQA such a great tool.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Workflow](#development-workflow)
- [Code Style Guidelines](#code-style-guidelines)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)

---

## Code of Conduct

This project and everyone participating in it is governed by our commitment to maintaining a welcoming and inclusive environment. By participating, you are expected to uphold this standard.

### Our Standards

- **Be respectful** and considerate of others
- **Be collaborative** and open to constructive feedback
- **Be inclusive** and welcoming to newcomers
- **Focus on what is best** for the community and the project

---

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+
- Git
- Basic understanding of FastAPI and React

### Setup Development Environment

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/promptqa.git
cd promptqa

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/promptqa.git

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup
cd ../frontend
npm install
```

---

## How Can I Contribute?

### 🐛 Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates.

**When submitting a bug report, include:**

- **Clear title** and description
- **Steps to reproduce** the issue
- **Expected behavior** vs actual behavior
- **Screenshots** if applicable
- **Environment details** (OS, Python version, Node version)
- **Error messages** or logs

### 💡 Suggesting Enhancements

Enhancement suggestions are welcome! Please provide:

- **Clear use case** - Why is this enhancement needed?
- **Proposed solution** - How should it work?
- **Alternatives considered** - Other ways to solve the problem
- **Impact** - Who benefits and how?

### 🔧 Contributing Code

We welcome code contributions! Here are areas where you can help:

#### Backend
- **New LLM Providers**: Add adapters for more providers
- **Evaluation Templates**: Create preset criteria for new domains
- **Performance**: Optimize database queries or API calls
- **Testing**: Add unit tests or integration tests
- **Documentation**: Improve code comments and docstrings

#### Frontend
- **UI Improvements**: Enhance components or add new ones
- **Accessibility**: Improve keyboard navigation, screen reader support
- **Responsive Design**: Better mobile/tablet experience
- **Visualizations**: New charts or data views
- **Performance**: Optimize rendering or bundle size

#### Documentation
- **Tutorials**: Step-by-step guides for common tasks
- **Examples**: Sample test cases or use cases
- **Translations**: Internationalization support
- **API docs**: Improve endpoint documentation

---

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Your Changes

- Write clean, maintainable code
- Follow existing code style
- Add comments for complex logic
- Update documentation if needed

### 3. Test Your Changes

```bash
# Backend testing
cd backend
python -m pytest  # If tests exist

# Frontend testing
cd frontend
npm run lint
npm run build  # Ensure it builds

# Manual testing
# Start both backend and frontend, test your changes thoroughly
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "feat: add support for Mistral AI provider"
```

### 5. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 6. Open a Pull Request

Go to GitHub and open a PR from your fork to the main repository.

---

## Code Style Guidelines

### Python (Backend)

#### Follow PEP 8
```python
# Good
def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts.

    Args:
        text1: First text
        text2: Second text

    Returns:
        Similarity score between 0 and 1
    """
    pass

# Bad
def calc_sim(t1,t2):
    pass
```

#### Type Hints
Always use type hints for function parameters and return values.

```python
# Good
def get_provider(provider_id: str) -> Dict[str, Any]:
    pass

# Bad
def get_provider(provider_id):
    pass
```

#### Docstrings
Use Google-style docstrings for all public functions.

```python
def send_request(self, model: str, messages: List[Dict]) -> Dict[str, Any]:
    """
    Send a request to the LLM API.

    Args:
        model: Model identifier (e.g., 'gpt-4')
        messages: List of message dictionaries with 'role' and 'content'

    Returns:
        Dictionary containing response, tokens, and metadata

    Raises:
        ValueError: If model is not supported
        HTTPError: If API request fails
    """
    pass
```

#### Error Handling
```python
# Good - Specific exception handling
try:
    result = await adapter.send_request(...)
except HTTPException as e:
    logger.error(f"API request failed: {e}")
    raise
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    raise HTTPException(status_code=400, detail=str(e))

# Bad - Bare except
try:
    result = await adapter.send_request(...)
except:
    pass
```

### JavaScript/React (Frontend)

#### Component Structure
```jsx
// Good
import React, { useState } from 'react';
import PropTypes from 'prop-types';

/**
 * Button component with variants
 * @param {Object} props
 * @param {string} props.variant - Button style variant
 * @param {Function} props.onClick - Click handler
 * @param {React.ReactNode} props.children - Button content
 */
const Button = ({ variant = 'primary', onClick, children }) => {
  return (
    <button
      onClick={onClick}
      className={`btn btn-${variant}`}
    >
      {children}
    </button>
  );
};

Button.propTypes = {
  variant: PropTypes.oneOf(['primary', 'secondary', 'danger']),
  onClick: PropTypes.func,
  children: PropTypes.node.isRequired
};

export default Button;
```

#### Hooks
```jsx
// Good - Custom hook
const useTestExecution = (testConfig) => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const runTest = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.runTest(testConfig);
      setResult(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return { loading, result, error, runTest };
};
```

#### Tailwind CSS
Use Tailwind utility classes consistently:

```jsx
// Good
<div className="flex items-center justify-between p-4 bg-white rounded-lg shadow">
  <h2 className="text-xl font-semibold text-gray-900">Title</h2>
  <button className="px-4 py-2 text-white bg-blue-600 rounded hover:bg-blue-700">
    Click Me
  </button>
</div>

// Avoid inline styles
<div style={{ padding: '16px' }}>  // Bad
```

---

## Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

### Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, missing semicolons, etc.)
- **refactor**: Code refactoring
- **perf**: Performance improvements
- **test**: Adding or updating tests
- **chore**: Maintenance tasks, dependencies

### Examples

```bash
feat(adapters): add support for Mistral AI provider

- Implement MistralAdapter class
- Add Mistral models to providers.json
- Update documentation with Mistral setup

Closes #123

---

fix(evaluation): handle JSON parsing errors gracefully

- Add try-catch for malformed JSON responses
- Extract JSON from markdown code blocks
- Add fallback to plain text parsing

Fixes #456

---

docs: update README with deployment instructions

- Add Docker deployment section
- Document environment variables
- Add troubleshooting guide
```

---

## Pull Request Process

### Before Submitting

1. **Ensure your code works**: Test thoroughly
2. **Follow code style guidelines**: Run linters
3. **Update documentation**: If you changed APIs or features
4. **Write clear commit messages**: Follow conventional commits
5. **Rebase on latest main**: `git pull --rebase upstream main`

### PR Template

```markdown
## Description
Brief description of what this PR does

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## How Has This Been Tested?
Describe the tests you ran to verify your changes

## Checklist
- [ ] My code follows the style guidelines of this project
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes

## Screenshots (if applicable)
Add screenshots to help explain your changes
```

### Review Process

1. **Maintainer reviews** your PR
2. **Address feedback** if any changes are requested
3. **Approval**: Once approved, a maintainer will merge your PR
4. **Celebrate** 🎉 Your contribution is now part of PromptQA!

---

## Adding a New LLM Provider

This is a common contribution. Here's how:

### 1. Create Adapter
```python
# backend/adapters/newprovider_adapter.py
from backend.adapters.base import BaseLLMAdapter

class NewProviderAdapter(BaseLLMAdapter):
    def __init__(self, api_key: str):
        super().__init__(api_key, base_url="https://api.newprovider.com")

    async def send_request(self, model: str, messages: List[Dict], **kwargs):
        # Implement API call logic
        pass

    # Implement other required methods
```

### 2. Update Provider Config
```json
// backend/config/providers.json
{
  "providers": {
    "newprovider": {
      "name": "New Provider",
      "base_url": "https://api.newprovider.com/v1/chat",
      "auth_type": "bearer",
      "models": [
        {
          "id": "model-name",
          "name": "Model Display Name",
          "context_window": 8192
        }
      ]
    }
  }
}
```

### 3. Register Adapter
```python
# backend/services/llm_service.py
ADAPTER_REGISTRY = {
    # ... existing adapters
    'newprovider': NewProviderAdapter
}
```

### 4. Test It
```python
# Test your adapter
adapter = NewProviderAdapter(api_key="test-key")
result = await adapter.send_request("model-name", [{"role": "user", "content": "Hello"}])
assert result['response']
```

### 5. Document It
Update README.md with:
- Setup instructions
- API key acquisition
- Supported models
- Any special considerations

---

## Need Help?

- **Questions**: Open a GitHub Discussion
- **Bugs**: Open an Issue
- **Security**: Email security@promptqa.example.com (do not open public issues)

---

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in the project

---

Thank you for contributing to PromptQA! 🙏
