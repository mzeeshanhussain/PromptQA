import React from 'react';
import Button from '../common/Button';
import Input from '../common/Input';
import Textarea from '../common/Textarea';
import { Plus, Trash2 } from 'lucide-react';

/**
 * Custom evaluation criteria builder
 * @param {Object} props
 * @param {Array} props.value - Array of criteria objects
 * @param {Function} props.onChange - Change handler
 */
const CriteriaBuilder = ({ value = [], onChange }) => {
  const addCriterion = () => {
    const newCriteria = [
      ...value,
      {
        name: '',
        description: '',
        weight: 1.0,
      },
    ];
    onChange(newCriteria);
  };

  const updateCriterion = (index, field, newValue) => {
    const newCriteria = [...value];
    newCriteria[index] = {
      ...newCriteria[index],
      [field]: newValue,
    };
    onChange(newCriteria);
  };

  const removeCriterion = (index) => {
    const newCriteria = value.filter((_, i) => i !== index);
    onChange(newCriteria);
  };

  const totalWeight = value.reduce((sum, c) => sum + (parseFloat(c.weight) || 0), 0);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <label className="block text-sm font-medium text-gray-700">
          Custom Evaluation Criteria
        </label>
        <Button type="button" variant="outline" size="sm" onClick={addCriterion}>
          <Plus className="w-4 h-4 mr-1" />
          Add Criterion
        </Button>
      </div>

      {value.length === 0 ? (
        <div className="text-center py-8 border-2 border-dashed border-gray-300 rounded-lg">
          <p className="text-gray-500">
            No criteria defined yet. Add criteria to evaluate responses.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {value.map((criterion, index) => (
            <div
              key={index}
              className="p-4 border-2 border-gray-200 rounded-lg space-y-3"
            >
              <div className="flex items-start justify-between">
                <h4 className="text-sm font-medium text-gray-700">
                  Criterion {index + 1}
                </h4>
                <button
                  type="button"
                  onClick={() => removeCriterion(index)}
                  className="text-red-600 hover:text-red-800"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <Input
                label="Name"
                value={criterion.name}
                onChange={(e) => updateCriterion(index, 'name', e.target.value)}
                placeholder="e.g., Accuracy, Clarity, Relevance"
                required
              />

              <Textarea
                label="Description"
                value={criterion.description}
                onChange={(e) => updateCriterion(index, 'description', e.target.value)}
                rows={2}
                placeholder="Describe what this criterion measures..."
                required
              />

              <Input
                label="Weight"
                type="number"
                value={criterion.weight}
                onChange={(e) =>
                  updateCriterion(index, 'weight', parseFloat(e.target.value) || 0)
                }
                min={0}
                max={10}
                step={0.1}
                required
                helper="Relative importance of this criterion"
              />
            </div>
          ))}

          {/* Total Weight Summary */}
          <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
            <span className="text-sm font-medium text-gray-700">Total Weight:</span>
            <span
              className={`text-sm font-semibold ${
                totalWeight === 0
                  ? 'text-red-600'
                  : totalWeight > 0
                  ? 'text-green-600'
                  : 'text-gray-600'
              }`}
            >
              {totalWeight.toFixed(1)}
            </span>
          </div>
        </div>
      )}
    </div>
  );
};

export default CriteriaBuilder;
