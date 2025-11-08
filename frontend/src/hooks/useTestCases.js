import { useState, useEffect, useCallback } from 'react';
import {
  listTestCases,
  getTestCase,
  createTestCase,
  updateTestCase,
  deleteTestCase,
  duplicateTestCase,
} from '../services/api';
import toast from 'react-hot-toast';

/**
 * Hook to manage test cases
 * @returns {Object} Test cases state and methods
 */
export const useTestCases = () => {
  const [testCases, setTestCases] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchTestCases = useCallback(async (params = {}) => {
    try {
      setLoading(true);
      setError(null);
      const data = await listTestCases(params);
      setTestCases(data.test_cases || []);
      return data;
    } catch (err) {
      setError(err.message);
      toast.error(`Failed to load test cases: ${err.message}`);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTestCases();
  }, [fetchTestCases]);

  const fetchTestCase = async (id) => {
    try {
      const data = await getTestCase(id);
      return data;
    } catch (err) {
      toast.error(`Failed to load test case: ${err.message}`);
      throw err;
    }
  };

  const createNew = async (testCase) => {
    try {
      const data = await createTestCase(testCase);
      toast.success('Test case created successfully!');
      await fetchTestCases();
      return data;
    } catch (err) {
      toast.error(`Failed to create test case: ${err.message}`);
      throw err;
    }
  };

  const update = async (id, testCase) => {
    try {
      const data = await updateTestCase(id, testCase);
      toast.success('Test case updated successfully!');
      await fetchTestCases();
      return data;
    } catch (err) {
      toast.error(`Failed to update test case: ${err.message}`);
      throw err;
    }
  };

  const remove = async (id) => {
    try {
      await deleteTestCase(id);
      toast.success('Test case deleted successfully!');
      await fetchTestCases();
    } catch (err) {
      toast.error(`Failed to delete test case: ${err.message}`);
      throw err;
    }
  };

  const duplicate = async (id) => {
    try {
      const data = await duplicateTestCase(id);
      toast.success('Test case duplicated successfully!');
      await fetchTestCases();
      return data;
    } catch (err) {
      toast.error(`Failed to duplicate test case: ${err.message}`);
      throw err;
    }
  };

  return {
    testCases,
    loading,
    error,
    fetchTestCases,
    fetchTestCase,
    createNew,
    update,
    remove,
    duplicate,
  };
};
