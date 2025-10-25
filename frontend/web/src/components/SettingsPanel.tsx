import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  SettingsIcon, 
  SaveIcon, 
  RefreshCwIcon,
  AlertCircleIcon,
  FolderIcon,
  ClockIcon,
  ShieldIcon,
  HardDriveIcon
} from 'lucide-react';

interface AppSettings {
  scan_settings: {
    default_scan_depth: number;
    exclude_hidden_files: boolean;
    exclude_system_files: boolean;
    max_file_size_mb: number;
    supported_extensions: string[];
  };
  analysis_settings: {
    similarity_threshold: number;
    clustering_algorithm: 'kmeans' | 'dbscan' | 'hierarchical';
    min_cluster_size: number;
    enable_content_analysis: boolean;
  };
  performance_settings: {
    max_concurrent_scans: number;
    cache_duration_hours: number;
    enable_background_processing: boolean;
    memory_limit_mb: number;
  };
  ui_settings: {
    theme: 'light' | 'dark' | 'auto';
    language: string;
    default_view: 'dashboard' | 'files' | 'analysis';
    show_advanced_options: boolean;
  };
}

const SettingsPanel: React.FC = () => {
  const [settings, setSettings] = useState<AppSettings>({
    scan_settings: {
      default_scan_depth: 5,
      exclude_hidden_files: true,
      exclude_system_files: true,
      max_file_size_mb: 1000,
      supported_extensions: ['.jpg', '.png', '.pdf', '.doc', '.txt', '.mp4', '.mp3']
    },
    analysis_settings: {
      similarity_threshold: 0.85,
      clustering_algorithm: 'kmeans',
      min_cluster_size: 3,
      enable_content_analysis: true
    },
    performance_settings: {
      max_concurrent_scans: 3,
      cache_duration_hours: 24,
      enable_background_processing: true,
      memory_limit_mb: 2048
    },
    ui_settings: {
      theme: 'light',
      language: 'en',
      default_view: 'dashboard',
      show_advanced_options: false
    }
  });
  
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);
  const [activeTab, setActiveTab] = useState<'scan' | 'analysis' | 'performance' | 'ui'>('scan');

  const API_BASE_URL = 'http://localhost:8000';

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    setLoading(true);
    try {
      // In a real app, you would fetch settings from the backend
      // const response = await axios.get(`${API_BASE_URL}/api/settings`);
      // setSettings(response.data);
      
      // For now, use default settings
      setMessage({ type: 'info', text: 'Settings loaded from local storage' });
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to load settings' });
    } finally {
      setLoading(false);
    }
  };

  const saveSettings = async () => {
    setSaving(true);
    try {
      // In a real app, you would save settings to the backend
      // await axios.post(`${API_BASE_URL}/api/settings`, settings);
      
      // For now, simulate save
      await new Promise(resolve => setTimeout(resolve, 1000));
      setMessage({ type: 'success', text: 'Settings saved successfully' });
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to save settings' });
    } finally {
      setSaving(false);
    }
  };

  const resetSettings = () => {
    if (confirm('Are you sure you want to reset all settings to defaults?')) {
      setSettings({
        scan_settings: {
          default_scan_depth: 5,
          exclude_hidden_files: true,
          exclude_system_files: true,
          max_file_size_mb: 1000,
          supported_extensions: ['.jpg', '.png', '.pdf', '.doc', '.txt', '.mp4', '.mp3']
        },
        analysis_settings: {
          similarity_threshold: 0.85,
          clustering_algorithm: 'kmeans',
          min_cluster_size: 3,
          enable_content_analysis: true
        },
        performance_settings: {
          max_concurrent_scans: 3,
          cache_duration_hours: 24,
          enable_background_processing: true,
          memory_limit_mb: 2048
        },
        ui_settings: {
          theme: 'light',
          language: 'en',
          default_view: 'dashboard',
          show_advanced_options: false
        }
      });
      setMessage({ type: 'info', text: 'Settings reset to defaults' });
    }
  };

  const updateSettings = (category: keyof AppSettings, updates: any) => {
    setSettings(prev => ({
      ...prev,
      [category]: { ...prev[category], ...updates }
    }));
  };

  const tabs = [
    { id: 'scan', name: 'Scan Settings', icon: FolderIcon },
    { id: 'analysis', name: 'Analysis', icon: SettingsIcon },
    { id: 'performance', name: 'Performance', icon: HardDriveIcon },
    { id: 'ui', name: 'Interface', icon: ShieldIcon }
  ];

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

      {/* Header */}
      <div className="flex justify-between items-center">
        <div className="flex space-x-4">
          <button
            onClick={saveSettings}
            disabled={saving}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-50 flex items-center space-x-2"
          >
            <SaveIcon className="h-4 w-4" />
            <span>{saving ? 'Saving...' : 'Save Settings'}</span>
          </button>
          
          <button
            onClick={loadSettings}
            className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 flex items-center space-x-2"
          >
            <RefreshCwIcon className="h-4 w-4" />
            <span>Reload</span>
          </button>
          
          <button
            onClick={resetSettings}
            className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
          >
            Reset to Defaults
          </button>
        </div>
      </div>

      {/* Settings Content */}
      <div className="bg-white rounded-lg shadow">
        {/* Tabs */}
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`py-3 px-4 border-b-2 font-medium text-sm flex items-center space-x-2 ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.name}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Tab Content */}
        <div className="p-6">
          {activeTab === 'scan' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Scan Configuration</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Default Scan Depth
                  </label>
                  <input
                    type="number"
                    value={settings.scan_settings.default_scan_depth}
                    onChange={(e) => updateSettings('scan_settings', { default_scan_depth: parseInt(e.target.value) })}
                    min="1"
                    max="20"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">Maximum directory depth to scan</p>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Max File Size (MB)
                  </label>
                  <input
                    type="number"
                    value={settings.scan_settings.max_file_size_mb}
                    onChange={(e) => updateSettings('scan_settings', { max_file_size_mb: parseInt(e.target.value) })}
                    min="1"
                    max="10000"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">Skip files larger than this size</p>
                </div>
              </div>
              
              <div className="space-y-3">
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="exclude_hidden"
                    checked={settings.scan_settings.exclude_hidden_files}
                    onChange={(e) => updateSettings('scan_settings', { exclude_hidden_files: e.target.checked })}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                  <label htmlFor="exclude_hidden" className="ml-2 text-sm text-gray-700">
                    Exclude hidden files and directories
                  </label>
                </div>
                
                <div className="flex items-center">
                  <input
                    type="checkbox"
                    id="exclude_system"
                    checked={settings.scan_settings.exclude_system_files}
                    onChange={(e) => updateSettings('scan_settings', { exclude_system_files: e.target.checked })}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                  <label htmlFor="exclude_system" className="ml-2 text-sm text-gray-700">
                    Exclude system files
                  </label>
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Supported File Extensions
                </label>
                <textarea
                  value={settings.scan_settings.supported_extensions.join(', ')}
                  onChange={(e) => updateSettings('scan_settings', { 
                    supported_extensions: e.target.value.split(',').map(ext => ext.trim()) 
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  rows={3}
                  placeholder=".jpg, .png, .pdf, .doc, .txt"
                />
                <p className="text-xs text-gray-500 mt-1">Comma-separated list of file extensions to process</p>
              </div>
            </div>
          )}

          {activeTab === 'analysis' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Analysis Configuration</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Similarity Threshold
                  </label>
                  <input
                    type="number"
                    value={settings.analysis_settings.similarity_threshold}
                    onChange={(e) => updateSettings('analysis_settings', { similarity_threshold: parseFloat(e.target.value) })}
                    min="0.1"
                    max="1.0"
                    step="0.01"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">Minimum similarity score to consider files as duplicates</p>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Clustering Algorithm
                  </label>
                  <select
                    value={settings.analysis_settings.clustering_algorithm}
                    onChange={(e) => updateSettings('analysis_settings', { clustering_algorithm: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="kmeans">K-Means</option>
                    <option value="dbscan">DBSCAN</option>
                    <option value="hierarchical">Hierarchical</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Minimum Cluster Size
                  </label>
                  <input
                    type="number"
                    value={settings.analysis_settings.min_cluster_size}
                    onChange={(e) => updateSettings('analysis_settings', { min_cluster_size: parseInt(e.target.value) })}
                    min="2"
                    max="50"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
              
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="content_analysis"
                  checked={settings.analysis_settings.enable_content_analysis}
                  onChange={(e) => updateSettings('analysis_settings', { enable_content_analysis: e.target.checked })}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                />
                <label htmlFor="content_analysis" className="ml-2 text-sm text-gray-700">
                  Enable deep content analysis (slower but more accurate)
                </label>
              </div>
            </div>
          )}

          {activeTab === 'performance' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Performance Settings</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Max Concurrent Scans
                  </label>
                  <input
                    type="number"
                    value={settings.performance_settings.max_concurrent_scans}
                    onChange={(e) => updateSettings('performance_settings', { max_concurrent_scans: parseInt(e.target.value) })}
                    min="1"
                    max="10"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Cache Duration (hours)
                  </label>
                  <input
                    type="number"
                    value={settings.performance_settings.cache_duration_hours}
                    onChange={(e) => updateSettings('performance_settings', { cache_duration_hours: parseInt(e.target.value) })}
                    min="1"
                    max="168"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Memory Limit (MB)
                  </label>
                  <input
                    type="number"
                    value={settings.performance_settings.memory_limit_mb}
                    onChange={(e) => updateSettings('performance_settings', { memory_limit_mb: parseInt(e.target.value) })}
                    min="512"
                    max="8192"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>
              
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="background_processing"
                  checked={settings.performance_settings.enable_background_processing}
                  onChange={(e) => updateSettings('performance_settings', { enable_background_processing: e.target.checked })}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                />
                <label htmlFor="background_processing" className="ml-2 text-sm text-gray-700">
                  Enable background processing for better performance
                </label>
              </div>
            </div>
          )}

          {activeTab === 'ui' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Interface Settings</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Theme
                  </label>
                  <select
                    value={settings.ui_settings.theme}
                    onChange={(e) => updateSettings('ui_settings', { theme: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="light">Light</option>
                    <option value="dark">Dark</option>
                    <option value="auto">Auto</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Default View
                  </label>
                  <select
                    value={settings.ui_settings.default_view}
                    onChange={(e) => updateSettings('ui_settings', { default_view: e.target.value })}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="dashboard">Dashboard</option>
                    <option value="files">File Manager</option>
                    <option value="analysis">Analysis</option>
                  </select>
                </div>
              </div>
              
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="advanced_options"
                  checked={settings.ui_settings.show_advanced_options}
                  onChange={(e) => updateSettings('ui_settings', { show_advanced_options: e.target.checked })}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                />
                <label htmlFor="advanced_options" className="ml-2 text-sm text-gray-700">
                  Show advanced options in UI
                </label>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SettingsPanel;