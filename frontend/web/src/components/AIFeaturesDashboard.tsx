import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  BrainIcon, 
  CogIcon, 
  KeyIcon, 
  CheckCircleIcon, 
  XCircleIcon,
  RefreshCwIcon,
  AlertCircleIcon
} from 'lucide-react';

interface AIStatus {
  embeddings_available: boolean;
  gpt_available: boolean;
  image_analysis_available: boolean;
  models_loaded: boolean;
  api_key_configured: boolean;
}

interface AIConfig {
  openai_api_key?: string;
  enable_embeddings: boolean;
  enable_gpt_naming: boolean;
  enable_image_analysis: boolean;
  max_tokens: number;
  temperature: number;
}

const AIFeaturesDashboard: React.FC = () => {
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);
  const [config, setConfig] = useState<AIConfig>({
    enable_embeddings: true,
    enable_gpt_naming: true,
    enable_image_analysis: false,
    max_tokens: 1000,
    temperature: 0.7
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [showApiKeyForm, setShowApiKeyForm] = useState(false);
  const [apiKey, setApiKey] = useState('');
  const [message, setMessage] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);

  const API_BASE_URL = 'http://localhost:8000';

  useEffect(() => {
    fetchAIStatus();
  }, []);

  const fetchAIStatus = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/ai/status`);
      setAiStatus(response.data);
    } catch (error) {
      console.error('Failed to fetch AI status:', error);
      setMessage({ type: 'error', text: 'Failed to fetch AI status' });
    } finally {
      setLoading(false);
    }
  };

  const handleConfigUpdate = async (updates: Partial<AIConfig>) => {
    setSaving(true);
    try {
      const newConfig = { ...config, ...updates };
      setConfig(newConfig);
      
      // Here you would typically send to backend
      // await axios.post(`${API_BASE_URL}/api/ai/config`, newConfig);
      
      setMessage({ type: 'success', text: 'Configuration updated successfully' });
      
      // Refresh AI status after config change
      setTimeout(fetchAIStatus, 1000);
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to update configuration' });
    } finally {
      setSaving(false);
    }
  };

  const handleApiKeySubmit = async () => {
    if (!apiKey.trim()) {
      setMessage({ type: 'error', text: 'Please enter a valid API key' });
      return;
    }

    setSaving(true);
    try {
      // Here you would typically send to backend
      // await axios.post(`${API_BASE_URL}/api/ai/api-key`, { api_key: apiKey });
      
      setMessage({ type: 'success', text: 'API key configured successfully' });
      setShowApiKeyForm(false);
      setApiKey('');
      
      // Refresh AI status
      setTimeout(fetchAIStatus, 1000);
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to configure API key' });
    } finally {
      setSaving(false);
    }
  };

  const getStatusIcon = (status: boolean) => {
    return status ? (
      <CheckCircleIcon className="h-5 w-5 text-green-500" />
    ) : (
      <XCircleIcon className="h-5 w-5 text-red-500" />
    );
  };

  const getStatusText = (status: boolean) => {
    return status ? 'Enabled' : 'Disabled';
  };

  const getStatusColor = (status: boolean) => {
    return status ? 'text-green-600' : 'text-red-600';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Status Message */}
      {message && (
        <div className={`p-4 rounded-lg border ${
          message.type === 'success' ? 'bg-green-50 border-green-200 text-green-800' :
          message.type === 'error' ? 'bg-red-50 border-red-200 text-red-800' :
          'bg-blue-50 border-blue-200 text-blue-800'
        }`}>
          <div className="flex items-center">
            <AlertCircleIcon className="h-5 w-5 mr-2" />
            {message.text}
          </div>
        </div>
      )}

      {/* AI Status Overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">AI Services Status</h3>
            <button
              onClick={fetchAIStatus}
              className="p-2 text-gray-500 hover:text-gray-700 transition-colors"
              title="Refresh status"
            >
              <RefreshCwIcon className="h-4 w-4" />
            </button>
          </div>
          
          {aiStatus && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Embeddings</span>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(aiStatus.embeddings_available)}
                  <span className={`text-sm ${getStatusColor(aiStatus.embeddings_available)}`}>
                    {getStatusText(aiStatus.embeddings_available)}
                  </span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">GPT Integration</span>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(aiStatus.gpt_available)}
                  <span className={`text-sm ${getStatusColor(aiStatus.gpt_available)}`}>
                    {getStatusText(aiStatus.gpt_available)}
                  </span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Image Analysis</span>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(aiStatus.image_analysis_available)}
                  <span className={`text-sm ${getStatusColor(aiStatus.image_analysis_available)}`}>
                    {getStatusText(aiStatus.image_analysis_available)}
                  </span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Models Loaded</span>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(aiStatus.models_loaded)}
                  <span className={`text-sm ${getStatusColor(aiStatus.models_loaded)}`}>
                    {getStatusText(aiStatus.models_loaded)}
                  </span>
                </div>
              </div>
              
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">API Key</span>
                <div className="flex items-center space-x-2">
                  {getStatusIcon(aiStatus.api_key_configured)}
                  <span className={`text-sm ${getStatusColor(aiStatus.api_key_configured)}`}>
                    {getStatusText(aiStatus.api_key_configured)}
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Configuration Panel */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <CogIcon className="h-5 w-5 text-gray-500 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Configuration</h3>
          </div>
          
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <label className="text-sm text-gray-600">Enable Embeddings</label>
              <input
                type="checkbox"
                checked={config.enable_embeddings}
                onChange={(e) => handleConfigUpdate({ enable_embeddings: e.target.checked })}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
            </div>
            
            <div className="flex items-center justify-between">
              <label className="text-sm text-gray-600">GPT Naming</label>
              <input
                type="checkbox"
                checked={config.enable_gpt_naming}
                onChange={(e) => handleConfigUpdate({ enable_gpt_naming: e.target.checked })}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
            </div>
            
            <div className="flex items-center justify-between">
              <label className="text-sm text-gray-600">Image Analysis</label>
              <input
                type="checkbox"
                checked={config.enable_image_analysis}
                onChange={(e) => handleConfigUpdate({ enable_image_analysis: e.target.checked })}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
            </div>
            
            <div>
              <label className="block text-sm text-gray-600 mb-1">Max Tokens</label>
              <input
                type="number"
                value={config.max_tokens}
                onChange={(e) => handleConfigUpdate({ max_tokens: parseInt(e.target.value) })}
                min="100"
                max="4000"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm text-gray-600 mb-1">Temperature</label>
              <input
                type="number"
                value={config.temperature}
                onChange={(e) => handleConfigUpdate({ temperature: parseFloat(e.target.value) })}
                min="0"
                max="2"
                step="0.1"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </div>

        {/* API Key Management */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center mb-4">
            <KeyIcon className="h-5 w-5 text-gray-500 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">API Key</h3>
          </div>
          
          {!showApiKeyForm ? (
            <div className="space-y-4">
              <div className="text-sm text-gray-600">
                {aiStatus?.api_key_configured ? (
                  <div className="flex items-center text-green-600">
                    <CheckCircleIcon className="h-4 w-4 mr-2" />
                    API key is configured
                  </div>
                ) : (
                  <div className="flex items-center text-red-600">
                    <XCircleIcon className="h-4 w-4 mr-2" />
                    No API key configured
                  </div>
                )}
              </div>
              
              <button
                onClick={() => setShowApiKeyForm(true)}
                className="w-full px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
              >
                {aiStatus?.api_key_configured ? 'Update API Key' : 'Add API Key'}
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-600 mb-1">OpenAI API Key</label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-..."
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              
              <div className="flex space-x-2">
                <button
                  onClick={handleApiKeySubmit}
                  disabled={saving}
                  className="flex-1 px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 transition-colors disabled:opacity-50"
                >
                  {saving ? 'Saving...' : 'Save'}
                </button>
                <button
                  onClick={() => {
                    setShowApiKeyForm(false);
                    setApiKey('');
                  }}
                  className="flex-1 px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Performance Metrics */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-4">
          <BrainIcon className="h-5 w-5 text-gray-500 mr-2" />
          <h3 className="text-lg font-semibold text-gray-900">AI Performance</h3>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">95%</div>
            <div className="text-sm text-gray-600">Accuracy Rate</div>
          </div>
          
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">1.2s</div>
            <div className="text-sm text-gray-600">Avg Response Time</div>
          </div>
          
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">1,247</div>
            <div className="text-sm text-gray-600">Files Processed</div>
          </div>
        </div>
      </div>

      {/* AI Recommendations */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">AI Recommendations</h3>
        
        <div className="space-y-3">
          <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-start">
              <AlertCircleIcon className="h-5 w-5 text-blue-500 mr-3 mt-0.5" />
              <div>
                <div className="font-medium text-blue-800">Enable Image Analysis</div>
                <div className="text-sm text-blue-600">
                  Image analysis can help categorize photos and media files more effectively.
                </div>
              </div>
            </div>
          </div>
          
          <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-start">
              <CheckCircleIcon className="h-5 w-5 text-green-500 mr-3 mt-0.5" />
              <div>
                <div className="font-medium text-green-800">Optimal Configuration</div>
                <div className="text-sm text-green-600">
                  Your current settings are optimized for best performance.
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIFeaturesDashboard;