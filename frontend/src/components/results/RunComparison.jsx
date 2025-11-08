import React from 'react';
import DiffViewer from './DiffViewer';
import { formatDuration, formatCost } from '../../utils/helpers';
import { Clock, DollarSign, Zap } from 'lucide-react';

/**
 * Side-by-side comparison of test runs
 * @param {Object} props
 * @param {Array} props.runs - Array of runs to compare
 */
const RunComparison = ({ runs = [] }) => {
  if (runs.length < 2) {
    return (
      <div className="text-center py-8 text-gray-600">
        Select at least 2 runs to compare
      </div>
    );
  }

  const responses = runs.map((run) => run.response || '');

  return (
    <div className="space-y-6">
      {/* Stats Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {runs.map((run, index) => (
          <div key={index} className="bg-white border-2 border-gray-200 rounded-lg p-4">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">
              Run {index + 1}
            </h4>
            <div className="space-y-2">
              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2 text-gray-600">
                  <Clock className="w-4 h-4" />
                  <span>Latency</span>
                </div>
                <span className="font-medium text-gray-900">
                  {formatDuration(run.latency_ms)}
                </span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2 text-gray-600">
                  <Zap className="w-4 h-4" />
                  <span>Tokens</span>
                </div>
                <span className="font-medium text-gray-900">
                  {run.total_tokens || 0}
                </span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2 text-gray-600">
                  <DollarSign className="w-4 h-4" />
                  <span>Cost</span>
                </div>
                <span className="font-medium text-gray-900">
                  {formatCost(run.cost)}
                </span>
              </div>
              {run.evaluation?.overall_score && (
                <div className="flex items-center justify-between text-sm pt-2 border-t">
                  <span className="text-gray-600">Score</span>
                  <span className="text-lg font-bold text-blue-600">
                    {run.evaluation.overall_score.toFixed(1)}
                  </span>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Response Comparison */}
      <div>
        <h4 className="text-sm font-semibold text-gray-900 mb-3">
          Response Comparison
        </h4>
        <DiffViewer texts={responses} />
      </div>
    </div>
  );
};

export default RunComparison;
