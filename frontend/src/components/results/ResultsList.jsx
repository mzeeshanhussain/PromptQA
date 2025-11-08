import React from 'react';
import { useNavigate } from 'react-router-dom';
import Badge from '../common/Badge';
import Button from '../common/Button';
import { formatDate, formatRelativeTime, formatCost } from '../../utils/helpers';
import { Eye, Download, Trash2, Clock } from 'lucide-react';
import { CardSkeleton } from '../common/Loading';

/**
 * Results list component
 * @param {Object} props
 * @param {Array} props.results - Array of results
 * @param {boolean} props.loading - Loading state
 * @param {Function} props.onDelete - Delete handler
 * @param {Function} props.onExport - Export handler
 */
const ResultsList = ({ results = [], loading = false, onDelete, onExport }) => {
  const navigate = useNavigate();

  if (loading) {
    return (
      <div className="grid grid-cols-1 gap-4">
        {Array.from({ length: 3 }).map((_, i) => (
          <CardSkeleton key={i} />
        ))}
      </div>
    );
  }

  if (results.length === 0) {
    return (
      <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
        <Clock className="w-12 h-12 text-gray-400 mx-auto mb-3" />
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          No results yet
        </h3>
        <p className="text-gray-600">
          Run some tests to see your results here.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {results.map((result) => (
        <div
          key={result.id}
          className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-shadow"
        >
          <div className="flex items-start justify-between">
            {/* Left Content */}
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h3 className="text-lg font-semibold text-gray-900">
                  {result.test_name || 'Unnamed Test'}
                </h3>
                <Badge variant={result.test_type === 'single_prompt' ? 'primary' : 'info'}>
                  {result.test_type === 'single_prompt' ? 'Single Prompt' : 'Conversation'}
                </Badge>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm mb-4">
                <div>
                  <span className="text-gray-500">Provider:</span>
                  <p className="font-medium text-gray-900">{result.provider}</p>
                </div>
                <div>
                  <span className="text-gray-500">Model:</span>
                  <p className="font-medium text-gray-900 truncate">
                    {result.model}
                  </p>
                </div>
                <div>
                  <span className="text-gray-500">Runs:</span>
                  <p className="font-medium text-gray-900">
                    {result.num_runs || 0}
                  </p>
                </div>
                <div>
                  <span className="text-gray-500">Cost:</span>
                  <p className="font-medium text-gray-900">
                    {formatCost(result.total_cost)}
                  </p>
                </div>
              </div>

              {result.evaluation?.overall_score && (
                <div className="mb-2">
                  <span className="text-sm text-gray-500 mr-2">Score:</span>
                  <span className="text-lg font-bold text-blue-600">
                    {result.evaluation.overall_score.toFixed(1)}
                  </span>
                </div>
              )}

              <p className="text-xs text-gray-500">
                {formatRelativeTime(result.created_at)}
              </p>
            </div>

            {/* Right Actions */}
            <div className="flex flex-col gap-2 ml-4">
              <Button
                size="sm"
                onClick={() => navigate(`/results/${result.id}`)}
              >
                <Eye className="w-4 h-4 mr-1" />
                View
              </Button>
              {onExport && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => onExport(result.id)}
                >
                  <Download className="w-4 h-4 mr-1" />
                  Export
                </Button>
              )}
              {onDelete && (
                <Button
                  size="sm"
                  variant="danger"
                  onClick={() => onDelete(result.id)}
                >
                  <Trash2 className="w-4 h-4 mr-1" />
                  Delete
                </Button>
              )}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default ResultsList;
