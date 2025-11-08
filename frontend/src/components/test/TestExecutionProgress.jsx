import React from 'react';
import { Loader2, CheckCircle, XCircle, Ban } from 'lucide-react';
import Button from '../common/Button';
import { TEST_STATUS } from '../../utils/constants';

/**
 * Test execution progress component
 * @param {Object} props
 * @param {string} props.status - Test status
 * @param {number} props.progress - Progress percentage (0-100)
 * @param {Function} props.onCancel - Cancel handler
 * @param {string} props.message - Status message
 */
const TestExecutionProgress = ({ status, progress = 0, onCancel, message }) => {
  const getStatusIcon = () => {
    switch (status) {
      case TEST_STATUS.COMPLETED:
        return <CheckCircle className="w-8 h-8 text-green-600" />;
      case TEST_STATUS.FAILED:
        return <XCircle className="w-8 h-8 text-red-600" />;
      case TEST_STATUS.CANCELLED:
        return <Ban className="w-8 h-8 text-gray-600" />;
      default:
        return <Loader2 className="w-8 h-8 text-blue-600 animate-spin" />;
    }
  };

  const getStatusText = () => {
    switch (status) {
      case TEST_STATUS.PENDING:
        return 'Preparing test...';
      case TEST_STATUS.RUNNING:
        return message || 'Running test...';
      case TEST_STATUS.COMPLETED:
        return 'Test completed successfully!';
      case TEST_STATUS.FAILED:
        return 'Test failed';
      case TEST_STATUS.CANCELLED:
        return 'Test cancelled';
      default:
        return 'Processing...';
    }
  };

  const isRunning = status === TEST_STATUS.PENDING || status === TEST_STATUS.RUNNING;
  const isComplete = status === TEST_STATUS.COMPLETED;
  const isFailed = status === TEST_STATUS.FAILED;

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <div className="flex flex-col items-center space-y-4">
        {/* Status Icon */}
        <div className="flex items-center justify-center">
          {getStatusIcon()}
        </div>

        {/* Status Text */}
        <div className="text-center">
          <h3 className="text-lg font-semibold text-gray-900">
            {getStatusText()}
          </h3>
          {message && status !== TEST_STATUS.RUNNING && (
            <p className="text-sm text-gray-600 mt-1">{message}</p>
          )}
        </div>

        {/* Progress Bar */}
        {isRunning && (
          <div className="w-full">
            <div className="flex items-center justify-between text-sm text-gray-600 mb-2">
              <span>Progress</span>
              <span>{Math.round(progress)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
              <div
                className="bg-blue-600 h-full transition-all duration-300 rounded-full"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Actions */}
        {isRunning && onCancel && (
          <Button variant="danger" onClick={onCancel}>
            Cancel Test
          </Button>
        )}

        {/* Status-specific messages */}
        {isComplete && (
          <div className="text-center text-sm text-gray-600">
            <p>Your test results are ready for review.</p>
          </div>
        )}

        {isFailed && (
          <div className="text-center text-sm text-red-600">
            <p>Please check the error details and try again.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default TestExecutionProgress;
