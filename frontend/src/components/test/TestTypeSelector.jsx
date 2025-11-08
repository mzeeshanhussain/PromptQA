import React from 'react';
import { MessageSquare, Layers } from 'lucide-react';
import { TEST_TYPES } from '../../utils/constants';

/**
 * Test type selector component
 * @param {Object} props
 * @param {string} props.value - Current test type
 * @param {Function} props.onChange - Change handler
 */
const TestTypeSelector = ({ value, onChange }) => {
  const testTypes = [
    {
      value: TEST_TYPES.SINGLE_PROMPT,
      label: 'Single Prompt',
      description: 'Test a single prompt with multiple runs',
      icon: MessageSquare,
    },
    {
      value: TEST_TYPES.CONVERSATION,
      label: 'Conversation',
      description: 'Test a conversation with message history',
      icon: Layers,
    },
  ];

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-medium text-gray-900">Test Type</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {testTypes.map((type) => {
          const Icon = type.icon;
          const isSelected = value === type.value;

          return (
            <button
              key={type.value}
              type="button"
              onClick={() => onChange(type.value)}
              className={`flex items-start gap-4 p-4 rounded-lg border-2 transition-all text-left ${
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
                <Icon className="w-5 h-5" />
              </div>
              <div className="flex-1">
                <h4
                  className={`font-semibold ${
                    isSelected ? 'text-blue-900' : 'text-gray-900'
                  }`}
                >
                  {type.label}
                </h4>
                <p
                  className={`text-sm mt-1 ${
                    isSelected ? 'text-blue-700' : 'text-gray-500'
                  }`}
                >
                  {type.description}
                </p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
};

export default TestTypeSelector;
