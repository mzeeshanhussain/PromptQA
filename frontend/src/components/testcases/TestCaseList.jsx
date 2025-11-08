import React from 'react';
import TestCaseCard from './TestCaseCard';
import { CardSkeleton } from '../common/Loading';
import { FileText } from 'lucide-react';

/**
 * Test case list component
 * @param {Object} props
 * @param {Array} props.testCases - Array of test cases
 * @param {boolean} props.loading - Loading state
 * @param {Function} props.onView - View handler
 * @param {Function} props.onRun - Run handler
 * @param {Function} props.onEdit - Edit handler
 * @param {Function} props.onDuplicate - Duplicate handler
 * @param {Function} props.onDelete - Delete handler
 */
const TestCaseList = ({
  testCases = [],
  loading = false,
  onView,
  onRun,
  onEdit,
  onDuplicate,
  onDelete,
}) => {
  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Array.from({ length: 6 }).map((_, i) => (
          <CardSkeleton key={i} />
        ))}
      </div>
    );
  }

  if (testCases.length === 0) {
    return (
      <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
        <FileText className="w-12 h-12 text-gray-400 mx-auto mb-3" />
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          No test cases yet
        </h3>
        <p className="text-gray-600">
          Create your first test case to get started.
        </p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {testCases.map((testCase) => (
        <TestCaseCard
          key={testCase.id}
          testCase={testCase}
          onView={onView}
          onRun={onRun}
          onEdit={onEdit}
          onDuplicate={onDuplicate}
          onDelete={onDelete}
        />
      ))}
    </div>
  );
};

export default TestCaseList;
