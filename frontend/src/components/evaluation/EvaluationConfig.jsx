import React from 'react';
import { Ban, Sparkles, Wrench, Scale } from 'lucide-react';
import { EVALUATION_MODES } from '../../utils/constants';
import CriteriaBuilder from './CriteriaBuilder';
import JudgeSelector from './JudgeSelector';
import Select from '../common/Select';
import { PRESET_LABELS } from '../../utils/constants';

/**
 * Evaluation configuration component
 * @param {Object} props
 * @param {Object} props.value - Current evaluation config
 * @param {Function} props.onChange - Change handler
 */
const EvaluationConfig = ({ value = {}, onChange }) => {
  const { mode = EVALUATION_MODES.DISABLED, preset, criteria, judge } = value;

  const modes = [
    {
      value: EVALUATION_MODES.DISABLED,
      label: 'No Evaluation',
      description: 'Skip evaluation and just run the test',
      icon: Ban,
    },
    {
      value: EVALUATION_MODES.PRESET,
      label: 'Preset Criteria',
      description: 'Use predefined evaluation criteria',
      icon: Sparkles,
    },
    {
      value: EVALUATION_MODES.CUSTOM,
      label: 'Custom Criteria',
      description: 'Define your own evaluation criteria',
      icon: Wrench,
    },
    {
      value: EVALUATION_MODES.JUDGE,
      label: 'LLM Judge',
      description: 'Use another LLM to evaluate responses',
      icon: Scale,
    },
  ];

  const handleModeChange = (newMode) => {
    onChange({ ...value, mode: newMode });
  };

  const presetOptions = Object.entries(PRESET_LABELS).map(([key, label]) => ({
    value: key,
    label,
  }));

  return (
    <div className="space-y-6">
      <h3 className="text-lg font-medium text-gray-900">Evaluation Configuration</h3>

      {/* Mode Selection */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {modes.map((modeOption) => {
          const Icon = modeOption.icon;
          const isSelected = mode === modeOption.value;

          return (
            <button
              key={modeOption.value}
              type="button"
              onClick={() => handleModeChange(modeOption.value)}
              className={`flex items-start gap-3 p-4 rounded-lg border-2 transition-all text-left ${
                isSelected
                  ? 'border-blue-600 bg-blue-50'
                  : 'border-gray-200 bg-white hover:border-gray-300'
              }`}
            >
              <div
                className={`p-2 rounded-lg ${
                  isSelected ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-600'
                }`}
              >
                <Icon className="w-4 h-4" />
              </div>
              <div className="flex-1">
                <h4
                  className={`font-semibold text-sm ${
                    isSelected ? 'text-blue-900' : 'text-gray-900'
                  }`}
                >
                  {modeOption.label}
                </h4>
                <p
                  className={`text-xs mt-1 ${
                    isSelected ? 'text-blue-700' : 'text-gray-500'
                  }`}
                >
                  {modeOption.description}
                </p>
              </div>
            </button>
          );
        })}
      </div>

      {/* Mode-specific Configuration */}
      {mode === EVALUATION_MODES.PRESET && (
        <Select
          label="Select Preset"
          options={presetOptions}
          value={preset || ''}
          onChange={(e) => onChange({ ...value, preset: e.target.value })}
          placeholder="Choose an evaluation preset"
          required
        />
      )}

      {mode === EVALUATION_MODES.CUSTOM && (
        <CriteriaBuilder
          value={criteria || []}
          onChange={(newCriteria) => onChange({ ...value, criteria: newCriteria })}
        />
      )}

      {mode === EVALUATION_MODES.JUDGE && (
        <JudgeSelector
          value={judge || {}}
          onChange={(newJudge) => onChange({ ...value, judge: newJudge })}
        />
      )}
    </div>
  );
};

export default EvaluationConfig;
