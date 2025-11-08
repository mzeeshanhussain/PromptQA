import React, { useState, useEffect } from 'react';
import Select from '../common/Select';
import Input from '../common/Input';
import { useProviders } from '../../hooks/useProviders';
import { Eye, EyeOff, CheckCircle } from 'lucide-react';

/**
 * Provider and model selector with API key input
 * @param {Object} props
 * @param {Object} props.value - Current value {provider, model, apiKey}
 * @param {Function} props.onChange - Change handler
 * @param {string} props.label - Component label
 * @param {boolean} props.required - Required field
 */
const ProviderSelector = ({ value = {}, onChange, label, required = false }) => {
  const { providers, fetchModels } = useProviders();
  const [models, setModels] = useState([]);
  const [loadingModels, setLoadingModels] = useState(false);
  const [showApiKey, setShowApiKey] = useState(false);
  const [tested, setTested] = useState(false);

  const { provider: rawProvider, model, apiKey } = value;
  
  // Normalize provider ID to lowercase (in case it comes from persisted state)
  const provider = rawProvider?.toLowerCase().trim();

  // Load models when provider changes
  useEffect(() => {
    if (provider) {
      loadModels(provider);
    } else {
      setModels([]);
    }
    setTested(false);
  }, [provider]);

  const loadModels = async (providerId) => {
    try {
      setLoadingModels(true);
      // Ensure provider ID is lowercase and valid
      const normalizedProviderId = providerId?.toLowerCase().trim();
      if (!normalizedProviderId) {
        console.error('Invalid provider ID:', providerId);
        return;
      }
      console.log('Loading models for provider:', normalizedProviderId);
      const modelsList = await fetchModels(normalizedProviderId);
      setModels(modelsList);
    } catch (error) {
      console.error('Failed to load models:', error);
      console.error('Provider ID used:', providerId);
    } finally {
      setLoadingModels(false);
    }
  };

  const handleProviderChange = (e) => {
    const newProvider = e.target.value;
    // Normalize to lowercase to ensure consistency
    const normalizedProvider = newProvider?.toLowerCase().trim();
    onChange({
      provider: normalizedProvider,
      model: '',
      apiKey: apiKey || '',
    });
  };

  const handleModelChange = (e) => {
    onChange({
      ...value,
      model: e.target.value,
    });
  };

  const handleApiKeyChange = (e) => {
    onChange({
      ...value,
      apiKey: e.target.value,
    });
    setTested(false);
  };

  const providerOptions = providers.map((p) => ({
    value: p.id,
    label: p.name,
  }));

  const modelOptions = models.map((m) => ({
    value: m.id,
    label: m.name || m.id,
  }));

  return (
    <div className="space-y-4">
      {label && (
        <h3 className="text-lg font-medium text-gray-900">
          {label}
          {required && <span className="text-red-500 ml-1">*</span>}
        </h3>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Provider Select */}
        <Select
          label="Provider"
          placeholder="Select a provider"
          options={providerOptions}
          value={provider || ''}
          onChange={handleProviderChange}
          required={required}
        />

        {/* Model Select */}
        <Select
          label="Model"
          placeholder={loadingModels ? 'Loading models...' : 'Select a model'}
          options={modelOptions}
          value={model || ''}
          onChange={handleModelChange}
          disabled={!provider || loadingModels}
          required={required}
        />
      </div>

      {/* API Key Input */}
      {provider && (
        <div className="relative">
          <Input
            label="API Key"
            type={showApiKey ? 'text' : 'password'}
            value={apiKey || ''}
            onChange={handleApiKeyChange}
            placeholder={`Enter your ${providers.find(p => p.id === provider)?.name || provider} API key`}
            required={required}
          />
          <button
            type="button"
            onClick={() => setShowApiKey(!showApiKey)}
            className="absolute right-3 top-9 text-gray-400 hover:text-gray-600"
          >
            {showApiKey ? (
              <EyeOff className="w-4 h-4" />
            ) : (
              <Eye className="w-4 h-4" />
            )}
          </button>
          {tested && (
            <div className="absolute right-10 top-9 text-green-600">
              <CheckCircle className="w-4 h-4" />
            </div>
          )}
        </div>
      )}

      {/* Helper Text */}
      {provider && (
        <p className="text-sm text-gray-500">
          Your API key is stored locally and never sent to our servers.
        </p>
      )}
    </div>
  );
};

export default ProviderSelector;
