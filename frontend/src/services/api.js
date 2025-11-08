import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 300000, // 5 minutes for long-running operations
});

// Request interceptor for debugging
apiClient.interceptors.request.use(
  (config) => {
    const fullUrl = `${config.baseURL}${config.url}`;
    console.log(`API Request: ${config.method?.toUpperCase()} ${fullUrl}`);
    console.log('Base URL:', config.baseURL);
    console.log('Request URL:', config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data);
      const message = error.response.data?.detail || error.response.data?.message || 'An error occurred';
      throw new Error(message);
    } else if (error.request) {
      // Request made but no response
      console.error('Network Error:', error.message);
      throw new Error('Network error. Please check your connection.');
    } else {
      // Error setting up request
      console.error('Request Error:', error.message);
      throw new Error(error.message);
    }
  }
);

// ===== Provider Methods =====

/**
 * Get list of available LLM providers
 * @returns {Promise<Array>} List of providers
 */
export const getProviders = async () => {
  const response = await apiClient.get('/api/providers');
  return response.data;
};

/**
 * Get models for a specific provider
 * @param {string} provider - Provider ID (e.g., 'openai', 'anthropic')
 * @returns {Promise<Array>} List of models
 */
export const getModels = async (provider) => {
  // Normalize provider ID to lowercase to match backend expectations
  const normalizedProvider = provider?.toLowerCase().trim();
  if (!normalizedProvider) {
    throw new Error('Provider ID is required');
  }
  const url = `/api/providers/${encodeURIComponent(normalizedProvider)}/models`;
  console.log('Fetching models from:', url);
  const response = await apiClient.get(url);
  return response.data;
};

/**
 * Test provider connection
 * @param {Object} config - Provider configuration
 * @param {string} config.provider - Provider name
 * @param {string} config.model - Model name
 * @param {string} config.api_key - API key
 * @returns {Promise<Object>} Test result
 */
export const testConnection = async (config) => {
  const response = await apiClient.post('/api/providers/test', config);
  return response.data;
};

// ===== Test Case Methods =====

/**
 * List all test cases
 * @param {Object} params - Query parameters
 * @param {number} params.skip - Number of items to skip
 * @param {number} params.limit - Number of items to return
 * @returns {Promise<Array>} List of test cases
 */
export const listTestCases = async (params = {}) => {
  const response = await apiClient.get('/api/test-cases', { params });
  return response.data;
};

/**
 * Get a single test case by ID
 * @param {string} id - Test case ID
 * @returns {Promise<Object>} Test case
 */
export const getTestCase = async (id) => {
  const response = await apiClient.get(`/api/test-cases/${id}`);
  return response.data;
};

/**
 * Create a new test case
 * @param {Object} testCase - Test case data (frontend format)
 * @returns {Promise<Object>} Created test case
 */
export const createTestCase = async (testCase) => {
  // Transform frontend format to backend format
  const backendTestCase = transformToTestCaseCreate(testCase);
  const response = await apiClient.post('/api/test-cases', backendTestCase);
  return response.data;
};

/**
 * Update an existing test case
 * @param {string} id - Test case ID
 * @param {Object} testCase - Updated test case data
 * @returns {Promise<Object>} Updated test case
 */
export const updateTestCase = async (id, testCase) => {
  const response = await apiClient.put(`/api/test-cases/${id}`, testCase);
  return response.data;
};

/**
 * Delete a test case
 * @param {string} id - Test case ID
 * @returns {Promise<void>}
 */
export const deleteTestCase = async (id) => {
  await apiClient.delete(`/api/test-cases/${id}`);
};

/**
 * Duplicate a test case
 * @param {string} id - Test case ID
 * @returns {Promise<Object>} Duplicated test case
 */
export const duplicateTestCase = async (id) => {
  const response = await apiClient.post(`/api/test-cases/${id}/duplicate`);
  return response.data;
};

// ===== Test Execution Methods =====

/**
 * Run a test (single prompt or conversation)
 * @param {Object} testConfig - Test configuration (will be wrapped in test_case)
 * @returns {Promise<Object>} Test result with result_id
 */
export const runTest = async (testConfig) => {
  // Backend expects: { test_case: TestCaseCreate, save_test_case: bool }
  // Convert frontend format to backend format
  const testCaseData = transformToTestCaseCreate(testConfig);
  const requestBody = {
    test_case: testCaseData,
    save_test_case: false
  };
  const response = await apiClient.post('/api/tests/run', requestBody);
  return response.data;
};

/**
 * Run a saved test case
 * @param {string} id - Test case ID
 * @returns {Promise<Object>} Test result with result_id
 */
export const runTestCase = async (id) => {
  const response = await apiClient.post(`/api/tests/run/${id}`);
  return response.data;
};

/**
 * Get test execution status
 * @param {string} testId - Test result ID
 * @returns {Promise<Object>} Test status
 */
export const getTestStatus = async (testId) => {
  const response = await apiClient.get(`/api/tests/${testId}/status`);
  return response.data;
};

/**
 * Cancel a running test
 * @param {string} testId - Test result ID
 * @returns {Promise<void>}
 */
export const cancelTest = async (testId) => {
  await apiClient.post(`/api/tests/${testId}/cancel`);
};

// ===== Results Methods =====

/**
 * List all test results
 * @param {Object} params - Query parameters
 * @param {number} params.skip - Number of items to skip
 * @param {number} params.limit - Number of items to return
 * @param {string} params.test_type - Filter by test type
 * @param {string} params.provider - Filter by provider
 * @returns {Promise<Array>} List of results
 */
export const listResults = async (params = {}) => {
  const response = await apiClient.get('/api/results', { params });
  return response.data;
};

/**
 * Get a single result by ID
 * @param {string} id - Result ID
 * @returns {Promise<Object>} Result
 */
export const getResult = async (id) => {
  const response = await apiClient.get(`/api/results/${id}`);
  return response.data;
};

/**
 * Delete a result
 * @param {string} id - Result ID
 * @returns {Promise<void>}
 */
export const deleteResult = async (id) => {
  await apiClient.delete(`/api/results/${id}`);
};

/**
 * Export result to file
 * @param {string} id - Result ID
 * @param {string} format - Export format ('json' or 'csv')
 * @returns {Promise<Blob>} File blob
 */
export const exportResult = async (id, format = 'json') => {
  const response = await apiClient.get(`/api/results/${id}/export`, {
    params: { format },
    responseType: 'blob',
  });
  return response.data;
};

/**
 * Get statistics for results
 * @returns {Promise<Object>} Statistics
 */
export const getStatistics = async () => {
  const response = await apiClient.get('/api/results/statistics');
  return response.data;
};

// ===== Evaluation Methods =====

/**
 * Get evaluation presets
 * @returns {Promise<Array>} List of presets
 */
export const getPresets = async () => {
  const response = await apiClient.get('/api/evaluation/presets');
  return response.data;
};

/**
 * Validate evaluation criteria
 * @param {Object} criteria - Evaluation criteria
 * @returns {Promise<Object>} Validation result
 */
export const validateCriteria = async (criteria) => {
  const response = await apiClient.post('/api/evaluation/validate', criteria);
  return response.data;
};

/**
 * Transform frontend test config format to backend TestCaseCreate format
 * @param {Object} frontendConfig - Frontend test configuration
 * @returns {Object} Backend TestCaseCreate object
 */
function transformToTestCaseCreate(frontendConfig) {
  const {
    test_type = 'single_prompt',
    provider,
    model,
    api_key, // Note: api_key is not stored in test case - remove it
    systemPrompt,
    prompt,
    numRuns = 1,
    temperature,
    maxTokens,
    conversationHistory,
    globalSystemPrompt,
    nextMessage,
    evaluation_config,
    ...rest
  } = frontendConfig;

  // Remove api_key from rest if present (it's not part of TestCaseCreate model)
  const { api_key: _, ...cleanRest } = rest;

  // Map test_type: 'single_prompt' -> 'single', 'conversation' -> 'single' (with conversation_history)
  const type = 'single'; // Backend uses 'single' for both, conversation is indicated by conversation_history

  // Determine the prompt - for conversation, use nextMessage; for single, use prompt
  const finalPrompt = test_type === 'conversation' ? (nextMessage || '') : (prompt || '');
  
  // Validate required fields
  if (!provider || !model) {
    throw new Error('Provider and model are required');
  }
  if (!finalPrompt || finalPrompt.trim().length === 0) {
    throw new Error('Prompt is required and cannot be empty');
  }

  // Build conversation history if it exists
  let conversation_history = null;
  if (test_type === 'conversation' && conversationHistory && Array.isArray(conversationHistory)) {
    conversation_history = conversationHistory
      .filter(msg => msg.content && msg.content.trim()) // Only include messages with content
      .map(msg => ({
        role: msg.role,
        content: msg.content
      }));
  }

  // Build the test case object according to TestCaseCreate model
  const testCase = {
    name: cleanRest.name || `Test - ${new Date().toLocaleString()}`,
    type: type,
    provider: provider,
    model: model,
    prompt: finalPrompt.trim(),
    runs: numRuns || 1,
    system_prompt: systemPrompt?.trim() || null,
    global_prompt: globalSystemPrompt?.trim() || null,
    conversation_history: conversation_history && conversation_history.length > 0 ? conversation_history : null,
    temperature: temperature || undefined,
    max_tokens: maxTokens || undefined,
    evaluation: evaluation_config ? transformEvaluationConfig(evaluation_config) : undefined
  };

  // Remove undefined and null fields (except where null is meaningful)
  Object.keys(testCase).forEach(key => {
    if (testCase[key] === undefined || (testCase[key] === null && !['system_prompt', 'global_prompt', 'conversation_history'].includes(key))) {
      delete testCase[key];
    }
  });

  return testCase;
}

/**
 * Transform frontend evaluation config to backend format
 * @param {Object} evalConfig - Frontend evaluation configuration
 * @returns {Object} Backend EvaluationConfig object
 */
function transformEvaluationConfig(evalConfig) {
  const { mode, preset, criteria, judge, ...rest } = evalConfig;
  
  // Disabled evaluation
  if (mode === 'disabled' || !mode) {
    return { type: 'none' };
  }

  // Preset or custom criteria evaluation
  if (mode === 'preset' || mode === 'custom') {
    const backendEval = {
      type: 'criteria'
    };

    if (mode === 'preset' && preset) {
      backendEval.preset = preset;
    } else if (mode === 'custom' && criteria && Array.isArray(criteria)) {
      backendEval.criteria = criteria.map(c => ({
        name: c.name || c.criterion,
        description: c.description || '',
        weight: c.weight || 1.0
      }));
    }

    // For criteria evaluation, we need a judge LLM
    // If judge config is provided, use it; otherwise evaluation might fail
    if (judge && judge.provider && judge.model) {
      backendEval.model_provider = judge.provider;
      backendEval.model = judge.model;
    }

    return backendEval;
  }

  // LLM Judge evaluation (treated as criteria-based with judge LLM)
  if (mode === 'judge' && judge) {
    const backendEval = {
      type: 'criteria',
      model_provider: judge.provider,
      model: judge.model
    };

    // If judge has instructions, we might need to convert them to criteria
    // For now, we'll just pass the judge config
    if (judge.instructions) {
      // You might want to parse instructions into criteria or store them separately
      // This is a simplified version
      backendEval.criteria = [{
        name: 'Overall Quality',
        description: judge.instructions || 'Evaluate the overall quality of the response',
        weight: 1.0
      }];
    }

    return backendEval;
  }

  // Fallback: no evaluation
  return { type: 'none' };
}

// Export API client for custom requests
export default apiClient;
