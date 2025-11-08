import React from 'react';
import ProviderSelector from '../test/ProviderSelector';
import Textarea from '../common/Textarea';

/**
 * LLM Judge selector component
 * @param {Object} props
 * @param {Object} props.value - Judge configuration
 * @param {Function} props.onChange - Change handler
 */
const JudgeSelector = ({ value = {}, onChange }) => {
  const { provider, model, apiKey, instructions = '' } = value;

  const handleProviderChange = (providerConfig) => {
    onChange({
      ...value,
      ...providerConfig,
    });
  };

  const handleInstructionsChange = (e) => {
    onChange({
      ...value,
      instructions: e.target.value,
    });
  };

  return (
    <div className="space-y-4">
      <ProviderSelector
        label="Judge LLM"
        value={{ provider, model, apiKey }}
        onChange={handleProviderChange}
        required
      />

      <Textarea
        label="Judge Instructions"
        value={instructions}
        onChange={handleInstructionsChange}
        rows={4}
        placeholder="Provide instructions for the judge LLM on how to evaluate the responses..."
        helper="Optional: Customize how the judge should evaluate the responses"
      />

      <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
        <h4 className="text-sm font-semibold text-blue-900 mb-2">
          How LLM Judge Works
        </h4>
        <ul className="text-sm text-blue-700 space-y-1 list-disc list-inside">
          <li>Another LLM will review each response</li>
          <li>It will provide scores and detailed feedback</li>
          <li>Judge instructions help customize the evaluation criteria</li>
          <li>Results include both quantitative scores and qualitative feedback</li>
        </ul>
      </div>
    </div>
  );
};

export default JudgeSelector;
