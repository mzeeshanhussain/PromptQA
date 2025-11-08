# PromptQA Frontend - Component Hierarchy

## Application Structure

```
App (React Router)
└── Layout
    ├── Header (Navigation)
    └── Main Content
        ├── Routes
        │   ├── Home (/)
        │   ├── TestCases (/test-cases)
        │   ├── Results (/results)
        │   ├── ResultDetailPage (/results/:id)
        │   └── Settings (/settings)
        └── Footer
```

## Page Component Trees

### 1. Home Page (Testing Wizard)
```
Home
├── Card (Step Container)
│   ├── TestTypeSelector
│   │   └── [Single Prompt | Conversation] buttons
│   │
│   ├── ProviderSelector
│   │   ├── Select (Provider)
│   │   ├── Select (Model)
│   │   └── Input (API Key)
│   │
│   ├── SinglePromptForm (if single_prompt)
│   │   ├── Textarea (System Prompt)
│   │   ├── Textarea (User Prompt)
│   │   └── Input fields (runs, temp, tokens)
│   │
│   ├── ConversationForm (if conversation)
│   │   ├── Textarea (Global System Prompt)
│   │   ├── Message Builder
│   │   │   └── [User/Assistant messages]
│   │   ├── Textarea (Next Message)
│   │   └── Input fields (runs, temp, tokens)
│   │
│   └── EvaluationConfig
│       ├── Mode Selector
│       ├── Select (Preset) - if preset mode
│       ├── CriteriaBuilder - if custom mode
│       │   └── [Criterion inputs with weights]
│       └── JudgeSelector - if judge mode
│           ├── ProviderSelector
│           └── Textarea (Instructions)
│
├── TestExecutionProgress (when running)
│   ├── Status Icon
│   ├── Status Text
│   ├── Progress Bar
│   └── Cancel Button
│
└── Navigation Buttons
    ├── Back Button
    ├── Save Test Case Button
    └── Next/Run Button
```

### 2. Test Cases Page
```
TestCases
├── Header
│   ├── Title & Description
│   └── Create New Button
│
├── TestCaseList
│   └── TestCaseCard[] (grid)
│       ├── Title & Badge
│       ├── Description
│       ├── Prompt Preview
│       ├── Metadata (provider, model)
│       ├── Date
│       └── Actions
│           ├── Run Button
│           ├── View Button
│           ├── Edit Icon
│           ├── Duplicate Icon
│           └── Delete Icon
│
└── Modal (Detail View)
    └── TestCaseDetail
        ├── Header with actions
        ├── Card (Metadata)
        ├── Card (Configuration)
        ├── Card (Test Content)
        │   ├── System Prompt
        │   ├── User Prompt
        │   └── Conversation History
        └── Card (Evaluation Config)
```

### 3. Results Page
```
Results
├── Header
│   ├── Title & Description
│   └── Refresh Button
│
├── ResultFilters
│   ├── Search Input
│   ├── Provider Select
│   └── Test Type Select
│
├── Results Count
│
└── ResultsList
    └── Result Cards[] (list)
        ├── Title & Badge
        ├── Metadata Grid
        │   ├── Provider
        │   ├── Model
        │   ├── Runs
        │   └── Cost
        ├── Evaluation Score
        ├── Date
        └── Actions
            ├── View Button
            ├── Export Button
            └── Delete Button
```

### 4. Result Detail Page
```
ResultDetailPage
├── Header
│   ├── Back Button
│   └── Actions
│       ├── Export JSON
│       ├── Export CSV
│       └── Delete Button
│
└── ResultDetail
    ├── Card (Header)
    │   ├── Title & Badge
    │   └── Metadata Grid
    │       ├── Created Date
    │       ├── Total Cost
    │       ├── Avg Latency
    │       └── Avg Tokens
    │
    ├── Card (Test Configuration)
    │   ├── System Prompt
    │   ├── User Prompt
    │   └── Conversation History
    │
    ├── EvaluationResults (if evaluated)
    │   ├── Overall Score
    │   ├── Individual Scores (bars)
    │   └── Feedback Text
    │
    ├── ScoreVisualization (if multiple runs)
    │   └── Chart (bar/line/radar)
    │
    └── Card (Individual Runs)
        ├── Run Cards[] (clickable)
        │   ├── Run Header (number, metrics)
        │   ├── Response Text
        │   └── Evaluation Score
        │
        └── RunComparison (if 2+ selected)
            ├── Stats Grid
            │   └── [Latency, Tokens, Cost, Score]
            └── DiffViewer
                └── Side-by-side responses
```

### 5. Settings Page
```
Settings
├── Header
│
├── Card (API Configuration)
│   ├── Input (API URL)
│   └── Save Button
│
├── Card (Data Management)
│   ├── Clear Cache Section
│   │   └── Clear Cache Button
│   └── Clear API Keys Section
│       └── Clear Keys Button
│
├── Card (About)
│   ├── Version
│   ├── Description
│   └── Features List
│
└── Card (Privacy Notice)
```

## Common Component Usage

### Reusable Components Used Throughout

```
Button
├── Variants: primary, secondary, danger, ghost, outline, success
├── Sizes: sm, md, lg
└── States: normal, loading, disabled

Input
├── Types: text, password, number
├── With label, error, helper text
└── Required indicator

Select
├── With label, error, helper text
├── Placeholder support
└── Custom chevron icon

Textarea
├── With label, error, helper text
├── Auto-resize
└── Custom scrollbar

Modal
├── Sizes: sm, md, lg, xl, full
├── Header with close button
├── Scrollable content
└── Optional footer

Card
├── With title or custom header
├── Main content area
└── Optional footer

Badge
├── Variants: status colors, semantic colors
└── Sizes: sm, md, lg

Loading
├── Spinner with text
├── Skeleton loaders
└── Full-screen overlay
```

## Data Flow

### 1. Test Execution Flow
```
Home Page
    ↓ (user configures test)
useTestExecution hook
    ↓ (calls API)
api.runTest()
    ↓ (returns job_id)
Polling starts (useEffect)
    ↓ (every 2 seconds)
api.getTestStatus(job_id)
    ↓ (status updates)
TestExecutionProgress
    ↓ (completion)
Result ready
    ↓
Navigate to ResultDetailPage
```

### 2. Test Case Management Flow
```
TestCases Page
    ↓
useTestCases hook
    ↓ (on mount)
api.listTestCases()
    ↓
TestCaseList displays
    ↓ (user clicks run)
api.runTestCase(id)
    ↓
useTestExecution takes over
    ↓
Same as Test Execution Flow
```

### 3. Results Viewing Flow
```
Results Page
    ↓
useResults hook
    ↓ (on mount)
api.listResults()
    ↓
ResultsList displays
    ↓ (user clicks view)
Navigate to ResultDetailPage
    ↓
api.getResult(id)
    ↓
ResultDetail displays
```

## State Management Pattern

### Custom Hooks Pattern
```javascript
// Hook structure
export const useCustomHook = () => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await apiCall();
      setData(result);
    } catch (err) {
      setError(err.message);
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return { data, loading, error, fetchData };
};
```

### Component State Pattern
```javascript
// Local UI state
const [formData, setFormData] = useState({});
const [step, setStep] = useState(1);

// API state from hooks
const { data, loading, error } = useCustomHook();

// Derived state
const canProceed = useMemo(() => {
  return validateForm(formData);
}, [formData]);
```

## Routing Structure

```
/ (Home)
    - Main testing interface
    - Wizard-style configuration
    - Test execution

/test-cases
    - List all test cases
    - Run/edit/delete operations
    - Modal for details

/results
    - List all results
    - Filtering and search
    - Navigate to details

/results/:id
    - Detailed result view
    - Multiple runs display
    - Export options

/settings
    - App configuration
    - Data management
    - About information

* (catch-all)
    - Redirect to home
```

## Component Communication

### Parent to Child (Props)
```javascript
<Component
  value={data}
  onChange={handleChange}
  onSubmit={handleSubmit}
/>
```

### Child to Parent (Callbacks)
```javascript
// Parent
const handleChange = (newValue) => {
  setData(newValue);
};

// Child
props.onChange(newValue);
```

### Sibling to Sibling (Lift State Up)
```javascript
// Parent holds shared state
const [sharedState, setSharedState] = useState();

// Pass to both siblings
<SiblingA value={sharedState} onChange={setSharedState} />
<SiblingB value={sharedState} />
```

## Best Practices Followed

1. **Single Responsibility**: Each component has one clear purpose
2. **DRY**: Common logic in hooks, common UI in shared components
3. **Composition**: Build complex UIs from simple components
4. **Props Validation**: JSDoc comments for prop types
5. **Error Boundaries**: Ready for error boundary implementation
6. **Loading States**: All async operations have loading states
7. **Error Handling**: Consistent error handling across app
8. **Accessibility**: Semantic HTML and ARIA labels
9. **Responsive**: Mobile-first design approach
10. **Performance**: Proper dependency arrays, memoization ready

---

This hierarchy shows the complete component structure and data flow of the PromptQA frontend application.
