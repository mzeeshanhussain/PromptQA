import { useState, useEffect } from 'react';
import { getProviders, getModels, testConnection } from '../services/api';
import toast from 'react-hot-toast';

/**
 * Hook to manage LLM providers and models
 * @returns {Object} Provider state and methods
 */
export const useProviders = () => {
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchProviders();
  }, []);

  const fetchProviders = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getProviders();
      setProviders(data);
    } catch (err) {
      setError(err.message);
      toast.error(`Failed to load providers: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const fetchModels = async (provider) => {
    try {
      const data = await getModels(provider);
      return data;
    } catch (err) {
      toast.error(`Failed to load models: ${err.message}`);
      throw err;
    }
  };

  const testProviderConnection = async (config) => {
    try {
      const result = await testConnection(config);
      toast.success('Connection test successful!');
      return result;
    } catch (err) {
      toast.error(`Connection test failed: ${err.message}`);
      throw err;
    }
  };

  return {
    providers,
    loading,
    error,
    fetchProviders,
    fetchModels,
    testProviderConnection,
  };
};
