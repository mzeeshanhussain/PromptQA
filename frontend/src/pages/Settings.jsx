import React, { useState } from 'react';
import Card from '../components/common/Card';
import Button from '../components/common/Button';
import Input from '../components/common/Input';
import { Save, Trash2, Database } from 'lucide-react';
import toast from 'react-hot-toast';
import { STORAGE_KEYS } from '../utils/constants';

/**
 * Settings page - App configuration and preferences
 */
const Settings = () => {
  const [apiUrl, setApiUrl] = useState(
    localStorage.getItem('api_url') || import.meta.env.VITE_API_URL || 'http://localhost:8000'
  );

  const handleSaveSettings = () => {
    localStorage.setItem('api_url', apiUrl);
    toast.success('Settings saved successfully!');
  };

  const handleClearCache = () => {
    if (window.confirm('Are you sure you want to clear all cached data?')) {
      // Clear specific cache items
      Object.values(STORAGE_KEYS).forEach((key) => {
        localStorage.removeItem(key);
      });
      toast.success('Cache cleared successfully!');
    }
  };

  const handleClearApiKeys = () => {
    if (
      window.confirm(
        'Are you sure you want to clear all saved API keys? You will need to re-enter them.'
      )
    ) {
      localStorage.removeItem(STORAGE_KEYS.API_KEYS);
      toast.success('API keys cleared successfully!');
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Settings</h1>
        <p className="text-gray-600">
          Configure your PromptQA application preferences
        </p>
      </div>

      <div className="space-y-6">
        {/* API Configuration */}
        <Card title="API Configuration">
          <div className="space-y-4">
            <Input
              label="API Base URL"
              value={apiUrl}
              onChange={(e) => setApiUrl(e.target.value)}
              placeholder="http://localhost:8000"
              helper="The base URL for the PromptQA backend API"
            />
            <Button onClick={handleSaveSettings}>
              <Save className="w-4 h-4 mr-2" />
              Save Settings
            </Button>
          </div>
        </Card>

        {/* Data Management */}
        <Card title="Data Management">
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div>
                <h4 className="font-semibold text-gray-900">Clear Cache</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Remove all cached data and preferences
                </p>
              </div>
              <Button variant="outline" onClick={handleClearCache}>
                <Database className="w-4 h-4 mr-2" />
                Clear Cache
              </Button>
            </div>

            <div className="flex items-center justify-between p-4 bg-red-50 rounded-lg">
              <div>
                <h4 className="font-semibold text-gray-900">Clear API Keys</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Remove all saved API keys from local storage
                </p>
              </div>
              <Button variant="danger" onClick={handleClearApiKeys}>
                <Trash2 className="w-4 h-4 mr-2" />
                Clear Keys
              </Button>
            </div>
          </div>
        </Card>

        {/* About */}
        <Card title="About PromptQA">
          <div className="space-y-3 text-sm text-gray-700">
            <p>
              <strong>Version:</strong> 1.0.0
            </p>
            <p>
              <strong>Description:</strong> A comprehensive testing framework for
              evaluating and comparing language model responses.
            </p>
            <div>
              <strong>Features:</strong>
              <ul className="list-disc list-inside mt-2 space-y-1 text-gray-600">
                <li>Single prompt and conversation testing</li>
                <li>Multiple LLM provider support</li>
                <li>Custom evaluation criteria</li>
                <li>LLM-as-a-judge evaluation</li>
                <li>Test case management</li>
                <li>Results comparison and analysis</li>
              </ul>
            </div>
            <div className="pt-4 border-t border-gray-200">
              <p className="text-gray-600">
                Built with React, FastAPI, and modern web technologies.
              </p>
            </div>
          </div>
        </Card>

        {/* Privacy Notice */}
        <Card>
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <h4 className="font-semibold text-blue-900 mb-2">Privacy Notice</h4>
            <p className="text-sm text-blue-700">
              All API keys and sensitive data are stored locally in your browser and
              are never sent to our servers. Your data remains private and secure.
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default Settings;
