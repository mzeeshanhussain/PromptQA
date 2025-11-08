import React from 'react';
import Card from '../common/Card';
import Badge from '../common/Badge';
import Button from '../common/Button';
import { formatDate, formatRelativeTime, truncateText } from '../../utils/helpers';
import { Play, Eye, Edit, Copy, Trash2 } from 'lucide-react';

/**
 * Test case card component
 * @param {Object} props
 * @param {Object} props.testCase - Test case data
 * @param {Function} props.onView - View handler
 * @param {Function} props.onRun - Run handler
 * @param {Function} props.onEdit - Edit handler
 * @param {Function} props.onDuplicate - Duplicate handler
 * @param {Function} props.onDelete - Delete handler
 */
const TestCaseCard = ({
  testCase,
  onView,
  onRun,
  onEdit,
  onDuplicate,
  onDelete,
}) => {
  return (
    <Card hoverable className="h-full flex flex-col">
      <div className="flex-1 space-y-3">
        {/* Title and Badge */}
        <div>
          <div className="flex items-start justify-between mb-2">
            <h3 className="text-lg font-semibold text-gray-900 flex-1">
              {testCase.name || 'Unnamed Test Case'}
            </h3>
          </div>
          <Badge
            variant={testCase.test_type === 'single_prompt' ? 'primary' : 'info'}
            size="sm"
          >
            {testCase.test_type === 'single_prompt' ? 'Single Prompt' : 'Conversation'}
          </Badge>
        </div>

        {/* Description */}
        {testCase.description && (
          <p className="text-sm text-gray-600 truncate-2-lines">
            {testCase.description}
          </p>
        )}

        {/* Prompt Preview */}
        {testCase.prompt && (
          <div className="bg-gray-50 p-3 rounded border border-gray-200">
            <p className="text-xs text-gray-500 mb-1">Prompt:</p>
            <p className="text-sm text-gray-700 truncate-2-lines">
              {truncateText(testCase.prompt, 150)}
            </p>
          </div>
        )}

        {/* Metadata */}
        <div className="grid grid-cols-2 gap-2 text-xs text-gray-600">
          <div>
            <span className="text-gray-500">Provider:</span>
            <p className="font-medium text-gray-900">{testCase.provider}</p>
          </div>
          <div>
            <span className="text-gray-500">Model:</span>
            <p className="font-medium text-gray-900 truncate">
              {testCase.model}
            </p>
          </div>
        </div>

        {/* Date */}
        <p className="text-xs text-gray-500">
          Updated {formatRelativeTime(testCase.updated_at)}
        </p>
      </div>

      {/* Actions */}
      <div className="grid grid-cols-2 gap-2 mt-4 pt-4 border-t border-gray-200">
        <Button
          size="sm"
          onClick={() => onRun(testCase.id)}
          className="w-full"
        >
          <Play className="w-4 h-4 mr-1" />
          Run
        </Button>
        <Button
          size="sm"
          variant="outline"
          onClick={() => onView(testCase.id)}
          className="w-full"
        >
          <Eye className="w-4 h-4 mr-1" />
          View
        </Button>
      </div>

      {/* Secondary Actions */}
      <div className="flex items-center justify-center gap-2 mt-2">
        {onEdit && (
          <button
            onClick={() => onEdit(testCase.id)}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            title="Edit"
          >
            <Edit className="w-4 h-4" />
          </button>
        )}
        {onDuplicate && (
          <button
            onClick={() => onDuplicate(testCase.id)}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            title="Duplicate"
          >
            <Copy className="w-4 h-4" />
          </button>
        )}
        {onDelete && (
          <button
            onClick={() => onDelete(testCase.id)}
            className="text-red-400 hover:text-red-600 transition-colors"
            title="Delete"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
      </div>
    </Card>
  );
};

export default TestCaseCard;
