import React, { useState } from 'react';
import Card from '../common/Card';
import Badge from '../common/Badge';
import Button from '../common/Button';
import EvaluationResults from '../evaluation/EvaluationResults';
import ScoreVisualization from '../evaluation/ScoreVisualization';
import RunComparison from './RunComparison';
import { formatDate, formatCost, formatDuration, calculateAverage } from '../../utils/helpers';
import {
  Calendar,
  DollarSign,
  Clock,
  Zap,
  Copy,
  BarChart3,
  MessageSquare,
} from 'lucide-react';
import { copyToClipboard } from '../../utils/helpers';
import toast from 'react-hot-toast';

/**
 * Detailed result view component
 * @param {Object} props
 * @param {Object} props.result - Result data
 */
const ResultDetail = ({ result }) => {
  const [selectedRuns, setSelectedRuns] = useState([]);
  const [showComparison, setShowComparison] = useState(false);

  if (!result) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Result not found</p>
      </div>
    );
  }

  const handleCopyResponse = async (text) => {
    const success = await copyToClipboard(text);
    if (success) {
      toast.success('Response copied to clipboard!');
    } else {
      toast.error('Failed to copy response');
    }
  };

  const toggleRunSelection = (index) => {
    setSelectedRuns((prev) =>
      prev.includes(index)
        ? prev.filter((i) => i !== index)
        : [...prev, index]
    );
  };

  // Calculate statistics
  const avgLatency = result.runs
    ? calculateAverage(result.runs.map((r) => r.latency_ms))
    : 0;

  const avgTokens = result.runs
    ? calculateAverage(result.runs.map((r) => r.total_tokens || 0))
    : 0;

  return (
    <div className="space-y-6">
      {/* Header Card */}
      <Card>
        <div className="space-y-4">
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                {result.test_name || 'Test Result'}
              </h1>
              <div className="flex items-center gap-2">
                <Badge variant={result.test_type === 'single_prompt' ? 'primary' : 'info'}>
                  {result.test_type === 'single_prompt' ? 'Single Prompt' : 'Conversation'}
                </Badge>
              </div>
            </div>
          </div>

          {/* Metadata Grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="flex items-start gap-2">
              <Calendar className="w-5 h-5 text-gray-400 mt-0.5" />
              <div>
                <p className="text-xs text-gray-500">Created</p>
                <p className="font-medium text-gray-900">
                  {formatDate(result.created_at, true)}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-2">
              <DollarSign className="w-5 h-5 text-gray-400 mt-0.5" />
              <div>
                <p className="text-xs text-gray-500">Total Cost</p>
                <p className="font-medium text-gray-900">
                  {formatCost(result.total_cost)}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-2">
              <Clock className="w-5 h-5 text-gray-400 mt-0.5" />
              <div>
                <p className="text-xs text-gray-500">Avg Latency</p>
                <p className="font-medium text-gray-900">
                  {formatDuration(avgLatency)}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-2">
              <Zap className="w-5 h-5 text-gray-400 mt-0.5" />
              <div>
                <p className="text-xs text-gray-500">Avg Tokens</p>
                <p className="font-medium text-gray-900">
                  {avgTokens.toFixed(0)}
                </p>
              </div>
            </div>
          </div>

          {/* Provider Info */}
          <div className="border-t pt-4">
            <h3 className="text-sm font-semibold text-gray-700 mb-2">
              Configuration
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Provider:</span>
                <p className="font-medium">{result.provider}</p>
              </div>
              <div>
                <span className="text-gray-500">Model:</span>
                <p className="font-medium">{result.model}</p>
              </div>
              <div>
                <span className="text-gray-500">Runs:</span>
                <p className="font-medium">{result.num_runs}</p>
              </div>
            </div>
          </div>
        </div>
      </Card>

      {/* Test Configuration */}
      <Card title="Test Configuration">
        <div className="space-y-4">
          {result.system_prompt && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                System Prompt
              </h4>
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm text-gray-700 whitespace-pre-wrap">
                  {result.system_prompt}
                </p>
              </div>
            </div>
          )}

          {result.prompt && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                User Prompt
              </h4>
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm text-gray-700 whitespace-pre-wrap">
                  {result.prompt}
                </p>
              </div>
            </div>
          )}

          {result.conversation_history && result.conversation_history.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                Conversation History
              </h4>
              <div className="space-y-2">
                {result.conversation_history.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`p-3 rounded-lg ${
                      msg.role === 'user'
                        ? 'bg-blue-50 border border-blue-200'
                        : 'bg-green-50 border border-green-200'
                    }`}
                  >
                    <p className="text-xs font-semibold mb-1 capitalize">
                      {msg.role}
                    </p>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">
                      {msg.content}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </Card>

      {/* Evaluation Results */}
      {result.evaluation && (
        <>
          <EvaluationResults evaluation={result.evaluation} />
          {result.runs && result.runs.length > 1 && (
            <ScoreVisualization runs={result.runs} type="bar" />
          )}
        </>
      )}

      {/* Individual Runs */}
      {result.runs && result.runs.length > 0 && (
        <Card
          title={
            <div className="flex items-center justify-between">
              <span>Individual Runs ({result.runs.length})</span>
              {selectedRuns.length >= 2 && (
                <Button
                  size="sm"
                  onClick={() => setShowComparison(!showComparison)}
                >
                  <BarChart3 className="w-4 h-4 mr-1" />
                  {showComparison ? 'Hide' : 'Show'} Comparison
                </Button>
              )}
            </div>
          }
        >
          {showComparison && selectedRuns.length >= 2 ? (
            <RunComparison
              runs={selectedRuns.map((i) => result.runs[i])}
              onClose={() => setShowComparison(false)}
            />
          ) : (
            <div className="space-y-4">
              {result.runs.map((run, index) => (
                <div
                  key={index}
                  className={`border-2 rounded-lg p-4 cursor-pointer transition-colors ${
                    selectedRuns.includes(index)
                      ? 'border-blue-600 bg-blue-50'
                      : 'border-gray-200 bg-gray-50'
                  }`}
                  onClick={() => toggleRunSelection(index)}
                >
                  <div className="flex items-start justify-between mb-3">
                    <h4 className="text-sm font-semibold text-gray-900">
                      Run {index + 1}
                    </h4>
                    <div className="flex items-center gap-4 text-xs text-gray-600">
                      <span>{formatDuration(run.latency_ms)}</span>
                      <span>{run.total_tokens || 0} tokens</span>
                      <span>{formatCost(run.cost)}</span>
                    </div>
                  </div>

                  <div className="bg-white p-3 rounded border border-gray-200">
                    <div className="flex items-start justify-between mb-2">
                      <span className="text-xs font-semibold text-gray-500">
                        Response
                      </span>
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleCopyResponse(run.response);
                        }}
                      >
                        <Copy className="w-3 h-3" />
                      </Button>
                    </div>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">
                      {run.response}
                    </p>
                  </div>

                  {run.evaluation && (
                    <div className="mt-3 pt-3 border-t border-gray-200">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold text-gray-500">
                          Evaluation Score
                        </span>
                        <span className="text-lg font-bold text-blue-600">
                          {run.evaluation.overall_score?.toFixed(1) || 'N/A'}
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              ))}

              {result.runs.length > 1 && (
                <p className="text-xs text-gray-500 text-center">
                  Click on runs to select them for comparison
                </p>
              )}
            </div>
          )}
        </Card>
      )}
    </div>
  );
};

export default ResultDetail;
