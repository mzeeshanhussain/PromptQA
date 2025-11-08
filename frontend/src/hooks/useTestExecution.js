import { useState, useEffect, useRef } from 'react';
import { runTest, runTestCase, getTestStatus, cancelTest } from '../services/api';
import { TEST_STATUS } from '../utils/constants';
import toast from 'react-hot-toast';

/**
 * Hook to manage test execution with polling
 * @returns {Object} Test execution state and methods
 */
export const useTestExecution = () => {
  const [jobId, setJobId] = useState(null);
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState(0);

  const pollingInterval = useRef(null);

  // Poll for test status
  useEffect(() => {
    if (!jobId) return;

    const pollStatus = async () => {
      try {
        const data = await getTestStatus(jobId);
        console.log('Polling status:', data);
        
        setStatus(data.status);

        // Calculate progress from progress object
        if (data.progress) {
          const { completed_runs, total_runs, percent_complete } = data.progress;
          if (total_runs && completed_runs !== undefined) {
            const progressValue = percent_complete || (completed_runs / total_runs) * 100;
            setProgress(progressValue);
          }
        } else if (data.status === 'completed') {
          // If completed but no progress object, set to 100%
          setProgress(100);
        }

        // Normalize status to lowercase for comparison
        const normalizedStatus = (data.status || '').toLowerCase();
        
        // Check if test is complete
        if (normalizedStatus === 'completed' || normalizedStatus === TEST_STATUS.COMPLETED) {
          console.log('Test completed via polling');
          setResult(data.result);
          setLoading(false);
          setProgress(100);
          setStatus(TEST_STATUS.COMPLETED);
          stopPolling();
          toast.success('Test completed successfully!');
        } else if (normalizedStatus === 'failed' || normalizedStatus === TEST_STATUS.FAILED) {
          setError(data.message || 'Test failed');
          setLoading(false);
          setStatus(TEST_STATUS.FAILED);
          stopPolling();
          toast.error(`Test failed: ${data.message || 'Unknown error'}`);
        } else if (normalizedStatus === 'cancelled' || normalizedStatus === TEST_STATUS.CANCELLED) {
          setLoading(false);
          setStatus(TEST_STATUS.CANCELLED);
          stopPolling();
          toast.info('Test was cancelled');
        } else if (normalizedStatus === 'running' || normalizedStatus === TEST_STATUS.RUNNING || normalizedStatus === 'pending' || normalizedStatus === TEST_STATUS.PENDING) {
          // Keep polling
          setLoading(true);
          setStatus(normalizedStatus === 'pending' ? TEST_STATUS.PENDING : TEST_STATUS.RUNNING);
        } else {
          console.warn('Unknown status:', data.status);
        }
      } catch (err) {
        console.error('Error polling status:', err);
        setError(err.message);
        setLoading(false);
        stopPolling();
        toast.error(`Failed to get test status: ${err.message}`);
      }
    };

    // Start polling
    pollingInterval.current = setInterval(pollStatus, 2000); // Poll every 2 seconds

    // Initial poll
    pollStatus();

    return () => {
      if (pollingInterval.current) {
        clearInterval(pollingInterval.current);
      }
    };
  }, [jobId]);

  const stopPolling = () => {
    if (pollingInterval.current) {
      clearInterval(pollingInterval.current);
      pollingInterval.current = null;
    }
  };

  const executeTest = async (testConfig) => {
    try {
      setLoading(true);
      setError(null);
      setStatus(TEST_STATUS.PENDING);
      setProgress(0);
      setResult(null);

      const data = await runTest(testConfig);
      console.log('Test execution response:', data);
      
      // Backend executes synchronously, so test may already be completed
      const testResultId = data.result_id || data.result?.id;
      const responseStatus = data.status?.toLowerCase();
      
      // If test is already completed, set result directly and stop (don't start polling)
      if ((responseStatus === 'completed' || responseStatus === TEST_STATUS.COMPLETED) && data.result) {
        console.log('Test already completed, setting result directly');
        setResult(data.result);
        setStatus(TEST_STATUS.COMPLETED);
        setProgress(100);
        setLoading(false);
        // Don't set jobId - this prevents polling from starting
        toast.success('Test completed successfully!');
        return data;
      }
      
      // If test is failed, handle error
      if (responseStatus === 'failed' || responseStatus === TEST_STATUS.FAILED) {
        setError(data.message || 'Test failed');
        setStatus(TEST_STATUS.FAILED);
        setLoading(false);
        toast.error(`Test failed: ${data.message || 'Unknown error'}`);
        return data;
      }
      
      // Otherwise, start polling for status updates (for async tests)
      if (testResultId) {
        console.log('Starting polling for test result:', testResultId);
        setJobId(testResultId);
        setStatus(responseStatus || TEST_STATUS.RUNNING);
      } else {
        throw new Error('No result_id in response');
      }

      return data;
    } catch (err) {
      console.error('Test execution error:', err);
      setError(err.message);
      setLoading(false);
      setStatus(TEST_STATUS.FAILED);
      toast.error(`Failed to start test: ${err.message}`);
      throw err;
    }
  };

  const executeTestCase = async (id) => {
    try {
      setLoading(true);
      setError(null);
      setStatus(TEST_STATUS.PENDING);
      setProgress(0);
      setResult(null);

      const data = await runTestCase(id);
      console.log('Test case execution response:', data);
      
      // Backend executes synchronously, so test may already be completed
      const testResultId = data.result_id || data.result?.id;
      const responseStatus = data.status?.toLowerCase();
      
      // If test is already completed, set result directly and stop (don't start polling)
      if ((responseStatus === 'completed' || responseStatus === TEST_STATUS.COMPLETED) && data.result) {
        console.log('Test already completed, setting result directly');
        setResult(data.result);
        setStatus(TEST_STATUS.COMPLETED);
        setProgress(100);
        setLoading(false);
        // Don't set jobId - this prevents polling from starting
        toast.success('Test completed successfully!');
        return data;
      }
      
      // If test is failed, handle error
      if (responseStatus === 'failed' || responseStatus === TEST_STATUS.FAILED) {
        setError(data.message || 'Test failed');
        setStatus(TEST_STATUS.FAILED);
        setLoading(false);
        toast.error(`Test failed: ${data.message || 'Unknown error'}`);
        return data;
      }
      
      // Otherwise, start polling for status updates (for async tests)
      if (testResultId) {
        console.log('Starting polling for test result:', testResultId);
        setJobId(testResultId);
        setStatus(responseStatus || TEST_STATUS.RUNNING);
      } else {
        throw new Error('No result_id in response');
      }

      return data;
    } catch (err) {
      console.error('Test execution error:', err);
      setError(err.message);
      setLoading(false);
      setStatus(TEST_STATUS.FAILED);
      toast.error(`Failed to start test: ${err.message}`);
      throw err;
    }
  };

  const cancel = async () => {
    if (!jobId) return;

    try {
      await cancelTest(jobId);
      setStatus('cancelled');
      setLoading(false);
      stopPolling();
      toast.info('Test cancelled');
    } catch (err) {
      toast.error(`Failed to cancel test: ${err.message}`);
      throw err;
    }
  };

  const reset = () => {
    stopPolling();
    setJobId(null);
    setStatus(null);
    setResult(null);
    setLoading(false);
    setError(null);
    setProgress(0);
  };

  return {
    jobId,
    status,
    result,
    loading,
    error,
    progress,
    executeTest,
    executeTestCase,
    cancel,
    reset,
  };
};
