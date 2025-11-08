import React from 'react';
import Textarea from '../common/Textarea';
import Input from '../common/Input';
import { DEFAULT_NUM_RUNS, MIN_RUNS, MAX_RUNS } from '../../utils/constants';

/**
 * Single prompt test form
 * @param {Object} props
 * @param {Object} props.value - Form values {systemPrompt, prompt, numRuns, temperature, maxTokens}
 * @param {Function} props.onChange - Change handler
 */
const SinglePromptForm = ({ value = {}, onChange }) => {
  const {
    systemPrompt = '',
    prompt = '',
    numRuns = DEFAULT_NUM_RUNS,
    temperature = 0.7,
    maxTokens = 1000,
  } = value;

  const handleChange = (field, newValue) => {
    onChange({
      ...value,
      [field]: newValue,
    });
  };

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-medium text-gray-900">Prompt Configuration</h3>

      {/* System Prompt */}
      <Textarea
        label="System Prompt"
        value={systemPrompt}
        onChange={(e) => handleChange('systemPrompt', e.target.value)}
        rows={3}
        placeholder="Enter system instructions (optional)"
        helper="System-level instructions that guide the model's behavior"
      />

      {/* User Prompt */}
      <Textarea
        label="User Prompt"
        value={prompt}
        onChange={(e) => handleChange('prompt', e.target.value)}
        rows={6}
        placeholder="Enter your prompt here..."
        required
        helper="The main prompt that will be sent to the model"
      />

      {/* Test Parameters */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Input
          label="Number of Runs"
          type="number"
          value={numRuns}
          onChange={(e) => handleChange('numRuns', parseInt(e.target.value) || 1)}
          min={MIN_RUNS}
          max={MAX_RUNS}
          required
          helper={`Run the test ${numRuns} time${numRuns > 1 ? 's' : ''}`}
        />

        <Input
          label="Temperature"
          type="number"
          value={temperature}
          onChange={(e) => handleChange('temperature', parseFloat(e.target.value) || 0)}
          min={0}
          max={2}
          step={0.1}
          helper="Controls randomness (0-2)"
        />

        <Input
          label="Max Tokens"
          type="number"
          value={maxTokens}
          onChange={(e) => handleChange('maxTokens', parseInt(e.target.value) || 0)}
          min={1}
          helper="Maximum response length"
        />
      </div>
    </div>
  );
};

export default SinglePromptForm;
