// API Configuration
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Test Types
export const TEST_TYPES = {
  SINGLE_PROMPT: 'single_prompt',
  CONVERSATION: 'conversation',
};

// Test Status
export const TEST_STATUS = {
  PENDING: 'pending',
  RUNNING: 'running',
  COMPLETED: 'completed',
  FAILED: 'failed',
  CANCELLED: 'cancelled',
};

// Status Colors for UI
export const STATUS_COLORS = {
  pending: 'bg-yellow-100 text-yellow-800 border-yellow-200',
  running: 'bg-blue-100 text-blue-800 border-blue-200',
  completed: 'bg-green-100 text-green-800 border-green-200',
  failed: 'bg-red-100 text-red-800 border-red-200',
  cancelled: 'bg-gray-100 text-gray-800 border-gray-200',
};

// Evaluation Modes
export const EVALUATION_MODES = {
  DISABLED: 'disabled',
  PRESET: 'preset',
  CUSTOM: 'custom',
  JUDGE: 'judge',
};

// Common Evaluation Presets
export const EVALUATION_PRESETS = {
  GENERAL_QUALITY: 'general_quality',
  ACCURACY: 'accuracy',
  CREATIVITY: 'creativity',
  HELPFULNESS: 'helpfulness',
  COHERENCE: 'coherence',
};

// Preset Labels
export const PRESET_LABELS = {
  general_quality: 'General Quality',
  accuracy: 'Accuracy',
  creativity: 'Creativity',
  helpfulness: 'Helpfulness',
  coherence: 'Coherence',
};

// LLM Providers
export const PROVIDERS = {
  OPENAI: 'openai',
  ANTHROPIC: 'anthropic',
  GEMINI: 'gemini',
  GROQ: 'groq',
  COHERE: 'cohere',
};

// Provider Labels
export const PROVIDER_LABELS = {
  openai: 'OpenAI',
  anthropic: 'Anthropic',
  gemini: 'Google Gemini',
  groq: 'Groq',
  cohere: 'Cohere',
};

// Provider Icons (using emojis for simplicity, can be replaced with actual icons)
export const PROVIDER_ICONS = {
  openai: '🤖',
  anthropic: '🔮',
  gemini: '✨',
  groq: '⚡',
  cohere: '🧠',
};

// Export Formats
export const EXPORT_FORMATS = {
  JSON: 'json',
  CSV: 'csv',
};

// Pagination
export const DEFAULT_PAGE_SIZE = 20;
export const PAGE_SIZE_OPTIONS = [10, 20, 50, 100];

// Default Values
export const DEFAULT_NUM_RUNS = 3;
export const DEFAULT_TEMPERATURE = 0.7;
export const DEFAULT_MAX_TOKENS = 1000;

// LocalStorage Keys
export const STORAGE_KEYS = {
  THEME: 'promptqa_theme',
  LAST_PROVIDER: 'promptqa_last_provider',
  LAST_MODEL: 'promptqa_last_model',
  API_KEYS: 'promptqa_api_keys', // Note: In production, use secure storage
};

// Date Formats
export const DATE_FORMAT = 'MMM dd, yyyy';
export const DATETIME_FORMAT = 'MMM dd, yyyy HH:mm';
export const TIME_FORMAT = 'HH:mm:ss';

// Validation
export const MIN_RUNS = 1;
export const MAX_RUNS = 20;
export const MIN_TEMPERATURE = 0;
export const MAX_TEMPERATURE = 2;
export const MIN_MAX_TOKENS = 1;
export const MAX_MAX_TOKENS = 100000;

// Chart Colors
export const CHART_COLORS = {
  primary: '#3b82f6',
  secondary: '#8b5cf6',
  success: '#10b981',
  warning: '#f59e0b',
  danger: '#ef4444',
  info: '#06b6d4',
};

// Score Ranges
export const SCORE_RANGES = {
  EXCELLENT: { min: 90, max: 100, color: 'text-green-600', bg: 'bg-green-50' },
  GOOD: { min: 70, max: 89, color: 'text-blue-600', bg: 'bg-blue-50' },
  FAIR: { min: 50, max: 69, color: 'text-yellow-600', bg: 'bg-yellow-50' },
  POOR: { min: 0, max: 49, color: 'text-red-600', bg: 'bg-red-50' },
};
