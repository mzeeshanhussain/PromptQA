import React from 'react';
import Input from '../common/Input';
import Select from '../common/Select';
import Button from '../common/Button';
import { Search, X } from 'lucide-react';
import { PROVIDER_LABELS, TEST_TYPES } from '../../utils/constants';

/**
 * Results filter component
 * @param {Object} props
 * @param {Object} props.filters - Current filter values
 * @param {Function} props.onChange - Filter change handler
 * @param {Function} props.onReset - Reset filters handler
 */
const ResultFilters = ({ filters = {}, onChange, onReset }) => {
  const handleFilterChange = (field, value) => {
    onChange({
      ...filters,
      [field]: value,
    });
  };

  const providerOptions = Object.entries(PROVIDER_LABELS).map(([key, label]) => ({
    value: key,
    label,
  }));

  const testTypeOptions = [
    { value: TEST_TYPES.SINGLE_PROMPT, label: 'Single Prompt' },
    { value: TEST_TYPES.CONVERSATION, label: 'Conversation' },
  ];

  const hasActiveFilters =
    filters.search || filters.provider || filters.test_type;

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-900">Filters</h3>
        {hasActiveFilters && (
          <Button variant="ghost" size="sm" onClick={onReset}>
            <X className="w-4 h-4 mr-1" />
            Clear
          </Button>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Search */}
        <div className="relative">
          <Input
            placeholder="Search results..."
            value={filters.search || ''}
            onChange={(e) => handleFilterChange('search', e.target.value)}
          />
          <Search className="absolute right-3 top-2.5 w-4 h-4 text-gray-400" />
        </div>

        {/* Provider Filter */}
        <Select
          placeholder="All Providers"
          options={providerOptions}
          value={filters.provider || ''}
          onChange={(e) => handleFilterChange('provider', e.target.value)}
        />

        {/* Test Type Filter */}
        <Select
          placeholder="All Test Types"
          options={testTypeOptions}
          value={filters.test_type || ''}
          onChange={(e) => handleFilterChange('test_type', e.target.value)}
        />
      </div>
    </div>
  );
};

export default ResultFilters;
