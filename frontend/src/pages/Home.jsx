import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Button from '../components/common/Button';
import Card from '../components/common/Card';
import ProviderSelector from '../components/test/ProviderSelector';
import TestTypeSelector from '../components/test/TestTypeSelector';
import SinglePromptForm from '../components/test/SinglePromptForm';
import ConversationForm from '../components/test/ConversationForm';
import EvaluationConfig from '../components/evaluation/EvaluationConfig';
import TestExecutionProgress from '../components/test/TestExecutionProgress';
import { useTestExecution } from '../hooks/useTestExecution';
import { TEST_TYPES, EVALUATION_MODES } from '../utils/constants';
import { ChevronRight, Save } from 'lucide-react';
import toast from 'react-hot-toast';
import { createTestCase } from '../services/api';

/**
 * Home page - Main testing interface with wizard-style flow
 */
const Home = () => {
  const navigate = useNavigate();
  const { executeTest, status, progress, result, loading, cancel, reset } = useTestExecution();

  const [step, setStep] = useState(1);
  const [testType, setTestType] = useState(TEST_TYPES.SINGLE_PROMPT);
  const [providerConfig, setProviderConfig] = useState({});
  const [testConfig, setTestConfig] = useState({});
  const [evaluationConfig, setEvaluationConfig] = useState({
    mode: EVALUATION_MODES.DISABLED,
  });

  const totalSteps = 4;

  // Navigate to next step
  const handleNext = () => {
    if (step < totalSteps) {
      setStep(step + 1);
    }
  };

  // Navigate to previous step
  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
    }
  };

  // Validate current step
  const canProceed = () => {
    switch (step) {
      case 1:
        return testType;
      case 2:
        return providerConfig.provider && providerConfig.model && providerConfig.apiKey;
      case 3:
        if (testType === TEST_TYPES.SINGLE_PROMPT) {
          return testConfig.prompt;
        } else {
          return testConfig.nextMessage;
        }
      case 4:
        return true;
      default:
        return false;
    }
  };

  // Save test case
  const handleSaveTestCase = async () => {
    try {
      const testCaseData = {
        name: `Test - ${new Date().toLocaleString()}`,
        test_type: testType,
        provider: providerConfig.provider,
        model: providerConfig.model,
        api_key: providerConfig.apiKey,
        ...testConfig,
        evaluation_config: evaluationConfig,
      };

      await createTestCase(testCaseData);
      toast.success('Test case saved successfully!');
    } catch (error) {
      toast.error(`Failed to save test case: ${error.message}`);
    }
  };

  // Run test
  const handleRunTest = async () => {
    try {
      const testData = {
        test_type: testType,
        provider: providerConfig.provider,
        model: providerConfig.model,
        api_key: providerConfig.apiKey,
        ...testConfig,
        evaluation_config: evaluationConfig,
      };

      await executeTest(testData);
    } catch (error) {
      console.error('Test execution error:', error);
    }
  };

  // View results
  const handleViewResults = () => {
    if (result?.id) {
      navigate(`/results/${result.id}`);
    }
  };

  // Reset and start over
  const handleStartOver = () => {
    reset();
    setStep(1);
    setTestType(TEST_TYPES.SINGLE_PROMPT);
    setProviderConfig({});
    setTestConfig({});
    setEvaluationConfig({ mode: EVALUATION_MODES.DISABLED });
  };

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          LLM Testing Wizard
        </h1>
        <p className="text-gray-600">
          Configure and run tests on your language models with comprehensive evaluation
        </p>
      </div>

      {/* Progress Steps */}
      {!loading && !result && (
        <div className="mb-8">
          <div className="flex items-center justify-between">
            {[
              { num: 1, label: 'Test Type' },
              { num: 2, label: 'Provider' },
              { num: 3, label: 'Configuration' },
              { num: 4, label: 'Evaluation' },
            ].map((s, idx) => (
              <React.Fragment key={s.num}>
                <div className="flex items-center">
                  <div
                    className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold transition-colors ${
                      step >= s.num
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-200 text-gray-600'
                    }`}
                  >
                    {s.num}
                  </div>
                  <span
                    className={`ml-2 font-medium hidden md:inline ${
                      step >= s.num ? 'text-gray-900' : 'text-gray-500'
                    }`}
                  >
                    {s.label}
                  </span>
                </div>
                {idx < 3 && (
                  <div
                    className={`flex-1 h-1 mx-4 rounded transition-colors ${
                      step > s.num ? 'bg-blue-600' : 'bg-gray-200'
                    }`}
                  />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Step Content */}
      {loading || result ? (
        <Card>
          <TestExecutionProgress
            status={status}
            progress={progress}
            onCancel={cancel}
          />
          {result && (
            <div className="mt-6 flex gap-3 justify-center">
              <Button onClick={handleViewResults}>View Results</Button>
              <Button variant="outline" onClick={handleStartOver}>
                Start New Test
              </Button>
            </div>
          )}
        </Card>
      ) : (
        <>
          {step === 1 && (
            <Card>
              <TestTypeSelector value={testType} onChange={setTestType} />
            </Card>
          )}

          {step === 2 && (
            <Card>
              <ProviderSelector
                label="Select LLM Provider"
                value={providerConfig}
                onChange={setProviderConfig}
                required
              />
            </Card>
          )}

          {step === 3 && (
            <Card>
              {testType === TEST_TYPES.SINGLE_PROMPT ? (
                <SinglePromptForm value={testConfig} onChange={setTestConfig} />
              ) : (
                <ConversationForm value={testConfig} onChange={setTestConfig} />
              )}
            </Card>
          )}

          {step === 4 && (
            <Card>
              <EvaluationConfig
                value={evaluationConfig}
                onChange={setEvaluationConfig}
              />
            </Card>
          )}

          {/* Navigation Buttons */}
          <div className="flex items-center justify-between mt-6">
            <Button
              variant="outline"
              onClick={handleBack}
              disabled={step === 1}
            >
              Back
            </Button>

            <div className="flex gap-3">
              {step === totalSteps && (
                <Button variant="secondary" onClick={handleSaveTestCase}>
                  <Save className="w-4 h-4 mr-1" />
                  Save Test Case
                </Button>
              )}

              {step < totalSteps ? (
                <Button onClick={handleNext} disabled={!canProceed()}>
                  Next
                  <ChevronRight className="w-4 h-4 ml-1" />
                </Button>
              ) : (
                <Button onClick={handleRunTest} disabled={!canProceed()}>
                  Run Test
                </Button>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default Home;
