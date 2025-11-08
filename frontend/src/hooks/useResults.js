import { useState, useEffect, useCallback } from 'react';
import { listResults, getResult, deleteResult, exportResult, getStatistics } from '../services/api';
import toast from 'react-hot-toast';

/**
 * Hook to manage test results
 * @returns {Object} Results state and methods
 */
export const useResults = () => {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [statistics, setStatistics] = useState(null);

  const fetchResults = useCallback(async (params = {}) => {
    try {
      setLoading(true);
      setError(null);
      const data = await listResults(params);
      setResults(data.results || []);
      return data;
    } catch (err) {
      setError(err.message);
      toast.error(`Failed to load results: ${err.message}`);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchResults();
  }, [fetchResults]);

  const fetchResult = async (id) => {
    try {
      const data = await getResult(id);
      return data;
    } catch (err) {
      toast.error(`Failed to load result: ${err.message}`);
      throw err;
    }
  };

  const remove = async (id) => {
    try {
      await deleteResult(id);
      toast.success('Result deleted successfully!');
      await fetchResults();
    } catch (err) {
      toast.error(`Failed to delete result: ${err.message}`);
      throw err;
    }
  };

  const exportToFile = async (id, format = 'json') => {
    try {
      const blob = await exportResult(id, format);

      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `result-${id}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

      toast.success(`Result exported as ${format.toUpperCase()}`);
    } catch (err) {
      toast.error(`Failed to export result: ${err.message}`);
      throw err;
    }
  };

  const fetchStatistics = async () => {
    try {
      const data = await getStatistics();
      setStatistics(data);
      return data;
    } catch (err) {
      toast.error(`Failed to load statistics: ${err.message}`);
      throw err;
    }
  };

  return {
    results,
    loading,
    error,
    statistics,
    fetchResults,
    fetchResult,
    remove,
    exportToFile,
    fetchStatistics,
  };
};
