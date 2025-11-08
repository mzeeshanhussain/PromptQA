# PromptQA Frontend - Project Structure

## Overview
Complete React frontend application for PromptQA with production-ready code (~5,000 lines of code).

## Technology Stack
- **React 18** with React Router
- **Tailwind CSS** for styling
- **Axios** for API calls
- **React Hot Toast** for notifications
- **Recharts** for data visualization
- **Lucide React** for icons

## File Structure

```
frontend/src/
├── main.jsx                        # Application entry point
├── App.jsx                         # Main app component with routing
├── index.css                       # Global styles and Tailwind imports
│
├── services/
│   └── api.js                      # Axios client with all API methods
│
├── hooks/
│   ├── useProviders.js             # Provider and model management
│   ├── useTestCases.js             # Test case CRUD operations
│   ├── useTestExecution.js         # Test execution with polling
│   └── useResults.js               # Results fetching and management
│
├── utils/
│   ├── constants.js                # Application constants
│   └── helpers.js                  # Utility functions
│
├── components/
│   ├── common/                     # Reusable components
│   │   ├── Button.jsx
│   │   ├── Input.jsx
│   │   ├── Select.jsx
│   │   ├── Textarea.jsx
│   │   ├── Modal.jsx
│   │   ├── Loading.jsx
│   │   ├── Card.jsx
│   │   ├── Badge.jsx
│   │   └── Toast.jsx
│   │
│   ├── layout/                     # Layout components
│   │   ├── Header.jsx
│   │   └── Layout.jsx
│   │
│   ├── test/                       # Test configuration components
│   │   ├── ProviderSelector.jsx
│   │   ├── TestTypeSelector.jsx
│   │   ├── SinglePromptForm.jsx
│   │   ├── ConversationForm.jsx
│   │   └── TestExecutionProgress.jsx
│   │
│   ├── evaluation/                 # Evaluation components
│   │   ├── EvaluationConfig.jsx
│   │   ├── CriteriaBuilder.jsx
│   │   ├── JudgeSelector.jsx
│   │   ├── EvaluationResults.jsx
│   │   └── ScoreVisualization.jsx
│   │
│   ├── results/                    # Results components
│   │   ├── ResultsList.jsx
│   │   ├── ResultDetail.jsx
│   │   ├── ResultFilters.jsx
│   │   ├── RunComparison.jsx
│   │   └── DiffViewer.jsx
│   │
│   └── testcases/                  # Test cases components
│       ├── TestCaseList.jsx
│       ├── TestCaseCard.jsx
│       └── TestCaseDetail.jsx
│
└── pages/                          # Page components
    ├── Home.jsx                    # Main testing wizard
    ├── TestCases.jsx               # Test cases management
    ├── Results.jsx                 # Results list with filters
    ├── ResultDetailPage.jsx        # Single result detail
    └── Settings.jsx                # Application settings
```

## Key Features Implemented

### 1. Core Application (3 files)
- ✅ React Router setup with navigation
- ✅ Global styling with Tailwind CSS
- ✅ Toast notifications configured

### 2. API Client & Services (1 file)
- ✅ Axios client with interceptors
- ✅ Provider methods (getProviders, getModels, testConnection)
- ✅ Test case methods (CRUD operations)
- ✅ Test execution methods (run, status polling, cancel)
- ✅ Results methods (list, get, delete, export, statistics)
- ✅ Evaluation methods (presets, validation)

### 3. Custom Hooks (4 files)
- ✅ useProviders - Fetch and manage LLM providers
- ✅ useTestCases - Test case CRUD with state management
- ✅ useTestExecution - Test execution with automatic polling
- ✅ useResults - Results management with export functionality

### 4. Common Components (9 files)
- ✅ Button with variants (primary, secondary, danger, ghost, outline)
- ✅ Input with label, error, and helper text
- ✅ Select dropdown with custom styling
- ✅ Textarea with auto-resize
- ✅ Modal with overlay and animations
- ✅ Loading spinner and skeleton components
- ✅ Card container with header/footer
- ✅ Badge with status variants
- ✅ Toast notification wrappers

### 5. Layout Components (2 files)
- ✅ Header with navigation and logo
- ✅ Layout wrapper with footer

### 6. Test Components (5 files)
- ✅ ProviderSelector - Choose LLM provider and model
- ✅ TestTypeSelector - Single prompt vs conversation
- ✅ SinglePromptForm - Form for single prompt tests
- ✅ ConversationForm - Multi-message conversation builder
- ✅ TestExecutionProgress - Real-time progress tracking

### 7. Evaluation Components (5 files)
- ✅ EvaluationConfig - Main evaluation configuration
- ✅ CriteriaBuilder - Custom criteria with weights
- ✅ JudgeSelector - LLM judge configuration
- ✅ EvaluationResults - Score display with feedback
- ✅ ScoreVisualization - Charts (bar, line, radar)

### 8. Results Components (5 files)
- ✅ ResultsList - Paginated results table
- ✅ ResultDetail - Comprehensive result view
- ✅ ResultFilters - Search and filter controls
- ✅ RunComparison - Side-by-side run comparison
- ✅ DiffViewer - Text difference highlighting

### 9. Test Cases Components (3 files)
- ✅ TestCaseList - Grid of test case cards
- ✅ TestCaseCard - Preview card with actions
- ✅ TestCaseDetail - Full test case view

### 10. Pages (5 files)
- ✅ Home - Wizard-style test creation interface
- ✅ TestCases - Saved test cases management
- ✅ Results - Results history with filters
- ✅ ResultDetailPage - Individual result view
- ✅ Settings - App configuration

### 11. Utilities (2 files)
- ✅ constants.js - All app constants
- ✅ helpers.js - 30+ utility functions

## Component Features

### Design System
- **Colors**: Blue primary (#3b82f6), semantic colors for status
- **Typography**: Clear hierarchy with Tailwind classes
- **Spacing**: Consistent spacing using Tailwind scale
- **Animations**: Smooth transitions and hover effects
- **Icons**: Lucide React icon set

### Responsive Design
- Mobile-first approach
- Breakpoints: sm (640px), md (768px), lg (1024px)
- Grid layouts adapt to screen size
- Touch-friendly button sizes

### Accessibility
- Semantic HTML elements
- ARIA labels where needed
- Keyboard navigation support
- Focus visible styles
- Screen reader friendly

### Error Handling
- Try-catch blocks in all async operations
- User-friendly error messages
- Toast notifications for feedback
- Loading states for async operations

### Performance
- React.memo for expensive components
- Lazy loading ready structure
- Efficient re-renders with proper dependencies
- Debounced search inputs

## API Integration

All API calls are handled through the centralized `services/api.js` file:

```javascript
// Example: Run a test
import { runTest } from '../services/api';

const testConfig = {
  test_type: 'single_prompt',
  provider: 'openai',
  model: 'gpt-4',
  api_key: 'sk-...',
  prompt: 'Test prompt',
  num_runs: 3
};

const result = await runTest(testConfig);
```

## State Management

Using React hooks for state management:
- Local component state with `useState`
- Side effects with `useEffect`
- Custom hooks for reusable logic
- Context ready (can be added if needed)

## Styling Approach

Tailwind CSS utility-first approach:
```jsx
<button className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-all">
  Click me
</button>
```

Custom utilities in `index.css`:
- `.custom-scrollbar` - Styled scrollbars
- `.card-hover` - Card hover effects
- `.focus-visible-ring` - Focus styles
- `.text-gradient` - Gradient text
- `.truncate-2-lines` - Multi-line truncation

## Getting Started

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
# .env
VITE_API_URL=http://localhost:8000
```

3. Run development server:
```bash
npm run dev
```

4. Build for production:
```bash
npm run build
```

## Next Steps

### Optional Enhancements:
1. **Authentication** - Add user authentication if needed
2. **Dark Mode** - Implement theme switching
3. **Internationalization** - Add i18n support
4. **Analytics** - Integrate analytics tracking
5. **PWA** - Convert to Progressive Web App
6. **Testing** - Add unit and integration tests
7. **Storybook** - Document components
8. **Error Boundary** - Global error handling

### Backend Integration:
1. Update `VITE_API_URL` in `.env`
2. Ensure CORS is configured on backend
3. Test all API endpoints
4. Handle authentication tokens if needed

## Code Quality

- **JSDoc Comments**: All components documented
- **PropTypes Ready**: Easy to add TypeScript or PropTypes
- **Consistent Naming**: Clear, descriptive names
- **DRY Principle**: Reusable components and hooks
- **Separation of Concerns**: Clear file organization

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## License

Part of the PromptQA project.
