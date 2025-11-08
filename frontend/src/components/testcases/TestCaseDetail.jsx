import React from 'react';
import Card from '../common/Card';
import Badge from '../common/Badge';
import Button from '../common/Button';
import { formatDate } from '../../utils/helpers';
import { Calendar, Play, Edit } from 'lucide-react';

/**
 * Test case detail view
 * @param {Object} props
 * @param {Object} props.testCase - Test case data
 * @param {Function} props.onRun - Run handler
 * @param {Function} props.onEdit - Edit handler
 */
const TestCaseDetail = ({ testCase, onRun, onEdit }) => {
  if (!testCase) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Test case not found</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Card */}
      <Card>
        <div className="space-y-4">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                {testCase.name || 'Unnamed Test Case'}
              </h1>
              <div className="flex items-center gap-2">
                <Badge
                  variant={testCase.test_type === 'single_prompt' ? 'primary' : 'info'}
                >
                  {testCase.test_type === 'single_prompt' ? 'Single Prompt' : 'Conversation'}
                </Badge>
              </div>
            </div>
            <div className="flex gap-2">
              {onEdit && (
                <Button variant="outline" onClick={() => onEdit(testCase.id)}>
                  <Edit className="w-4 h-4 mr-1" />
                  Edit
                </Button>
              )}
              {onRun && (
                <Button onClick={() => onRun(testCase.id)}>
                  <Play className="w-4 h-4 mr-1" />
                  Run Test
                </Button>
              )}
            </div>
          </div>

          {testCase.description && (
            <p className="text-gray-600">{testCase.description}</p>
          )}

          {/* Metadata */}
          <div className="flex items-center gap-4 text-sm text-gray-600">
            <div className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              <span>Created {formatDate(testCase.created_at)}</span>
            </div>
            <div className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              <span>Updated {formatDate(testCase.updated_at)}</span>
            </div>
          </div>
        </div>
      </Card>

      {/* Configuration */}
      <Card title="Configuration">
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Provider:</span>
            <p className="font-medium text-gray-900">{testCase.provider}</p>
          </div>
          <div>
            <span className="text-gray-500">Model:</span>
            <p className="font-medium text-gray-900">{testCase.model}</p>
          </div>
          <div>
            <span className="text-gray-500">Runs:</span>
            <p className="font-medium text-gray-900">{testCase.num_runs}</p>
          </div>
          {testCase.temperature !== undefined && (
            <div>
              <span className="text-gray-500">Temperature:</span>
              <p className="font-medium text-gray-900">{testCase.temperature}</p>
            </div>
          )}
          {testCase.max_tokens && (
            <div>
              <span className="text-gray-500">Max Tokens:</span>
              <p className="font-medium text-gray-900">{testCase.max_tokens}</p>
            </div>
          )}
        </div>
      </Card>

      {/* Test Content */}
      <Card title="Test Content">
        <div className="space-y-4">
          {testCase.system_prompt && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                System Prompt
              </h4>
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm text-gray-700 whitespace-pre-wrap">
                  {testCase.system_prompt}
                </p>
              </div>
            </div>
          )}

          {testCase.prompt && (
            <div>
              <h4 className="text-sm font-semibold text-gray-700 mb-2">
                User Prompt
              </h4>
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm text-gray-700 whitespace-pre-wrap">
                  {testCase.prompt}
                </p>
              </div>
            </div>
          )}

          {testCase.conversation_history &&
            testCase.conversation_history.length > 0 && (
              <div>
                <h4 className="text-sm font-semibold text-gray-700 mb-2">
                  Conversation History
                </h4>
                <div className="space-y-2">
                  {testCase.conversation_history.map((msg, idx) => (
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

      {/* Evaluation Configuration */}
      {testCase.evaluation_config && (
        <Card title="Evaluation Configuration">
          <div className="space-y-3">
            <div>
              <span className="text-sm text-gray-500">Mode:</span>
              <p className="font-medium text-gray-900 capitalize">
                {testCase.evaluation_config.mode?.replace(/_/g, ' ')}
              </p>
            </div>

            {testCase.evaluation_config.preset && (
              <div>
                <span className="text-sm text-gray-500">Preset:</span>
                <p className="font-medium text-gray-900 capitalize">
                  {testCase.evaluation_config.preset.replace(/_/g, ' ')}
                </p>
              </div>
            )}

            {testCase.evaluation_config.criteria &&
              testCase.evaluation_config.criteria.length > 0 && (
                <div>
                  <span className="text-sm text-gray-500">Custom Criteria:</span>
                  <ul className="mt-2 space-y-2">
                    {testCase.evaluation_config.criteria.map((criterion, idx) => (
                      <li key={idx} className="bg-gray-50 p-2 rounded">
                        <p className="font-medium text-sm">{criterion.name}</p>
                        <p className="text-xs text-gray-600">
                          {criterion.description}
                        </p>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
          </div>
        </Card>
      )}
    </div>
  );
};

export default TestCaseDetail;
