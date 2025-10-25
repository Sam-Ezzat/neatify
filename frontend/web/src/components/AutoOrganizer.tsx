import React, { useState, useEffect } from 'react';
import { 
  SparklesIcon,
  FolderIcon,
  ArrowRightIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import axios from 'axios';
import NextStepButton from './NextStepButton';
import WorkflowManager from '../utils/workflow';

interface FileItem {
  name: string;
  path: string;
  type: 'file' | 'directory';
  size?: number;
  modified?: string;
  extension?: string;
}

interface AIGroup {
  id: string;
  name: string;
  description: string;
  files: FileItem[];
  reasoning: string;
  confidence: number;
}

interface AutoOrganizerProps {
  selectedFiles: FileItem[];
  onGroupsCreated: (groups: AIGroup[]) => void;
  className?: string;
}

const AutoOrganizer: React.FC<AutoOrganizerProps> = ({
  selectedFiles,
  onGroupsCreated,
  className = ""
}) => {
  const [isProcessing, setIsProcessing] = useState(false);
  const [groups, setGroups] = useState<AIGroup[]>([]);
  const [error, setError] = useState<string>('');
  const [hasApiKey, setHasApiKey] = useState(false);
  const [isCheckingApiKey, setIsCheckingApiKey] = useState(true);
  const [forceEnable, setForceEnable] = useState(false);
  const [isApplying, setIsApplying] = useState(false);
  const [applySuccess, setApplySuccess] = useState(false);

  useEffect(() => {
    checkApiKey();
    
    // Restore groups from localStorage if they exist
    const savedGroups = localStorage.getItem('neatify_ai_groups');
    if (savedGroups) {
      try {
        const parsedGroups = JSON.parse(savedGroups);
        setGroups(parsedGroups);
      } catch (e) {
        console.error('Failed to restore groups from localStorage:', e);
        localStorage.removeItem('neatify_ai_groups');
      }
    }
  }, []);

  // Also check API key when selectedFiles change (component becomes active)
  useEffect(() => {
    if (selectedFiles.length > 0) {
      checkApiKey();
    }
  }, [selectedFiles.length]);

  const checkApiKey = async () => {
    setIsCheckingApiKey(true);
    try {
      const response = await axios.get('http://localhost:8000/api/ai/status', {
        // Add cache-busting parameter to ensure fresh data
        params: { _t: Date.now() },
        timeout: 5000 // 5 second timeout
      });
      console.log('API Status Response:', response.data); // Debug log
      const apiKeyConfigured = response.data.api_key_configured || response.data.gpt_available;
      setHasApiKey(apiKeyConfigured);
      console.log('API Key Configured:', apiKeyConfigured); // Debug log
      
      // Clear any previous error if API key is now configured
      if (apiKeyConfigured && error.includes('API key')) {
        setError('');
      }
    } catch (error) {
      console.error('Error checking API key:', error);
      // Don't set hasApiKey to false on network errors - let user try anyway
      if (axios.isAxiosError(error) && error.code === 'ECONNREFUSED') {
        setError('Backend server not available. You can still try to organize files.');
      } else {
        setHasApiKey(false);
      }
    } finally {
      setIsCheckingApiKey(false);
    }
  };

  const handleAutoOrganize = async () => {
    if (selectedFiles.length === 0) {
      setError('Please select some files first');
      return;
    }

    if (!hasApiKey) {
      setError('OpenAI API key not configured. Please check your settings.');
      return;
    }

    setIsProcessing(true);
    setError('');

    try {
      const response = await axios.post('http://localhost:8000/api/ai/auto-organize', {
        files: selectedFiles.map(f => ({
          name: f.name,
          path: f.path,
          extension: f.extension || '',
          size: f.size || 0
        }))
      });

      const aiGroups = response.data.groups || [];
      setGroups(aiGroups);
      onGroupsCreated(aiGroups);
      
      // Store groups in localStorage to persist across page changes
      localStorage.setItem('neatify_ai_groups', JSON.stringify(aiGroups));
      
      // Mark organize step as completed
      WorkflowManager.markStepCompleted('organize');
      
    } catch (error) {
      console.error('Error in auto-organize:', error);
      setError(
        axios.isAxiosError(error) 
          ? error.response?.data?.detail || 'Failed to organize files'
          : 'An unexpected error occurred'
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const handleApplyChanges = async () => {
    if (groups.length === 0) {
      setError('No groups to apply');
      return;
    }

    setIsApplying(true);
    setError('');
    setApplySuccess(false);

    try {
      // Send organize request to backend
      const response = await axios.post('http://localhost:8000/api/organize', {
        groups: groups.map(g => ({
          folder_name: g.name,
          files: g.files.map((f: any) => f.path)
        }))
      });

      if (response.data.success) {
        setApplySuccess(true);
        WorkflowManager.markStepCompleted('complete');
        
        // Clear groups from state and localStorage after successful application
        setTimeout(() => {
          setGroups([]);
          localStorage.removeItem('neatify_ai_groups');
        }, 3000);
      } else {
        setError(response.data.message || 'Failed to apply changes');
      }
    } catch (error) {
      console.error('Error applying changes:', error);
      setError(
        axios.isAxiosError(error)
          ? error.response?.data?.detail || 'Failed to apply organization'
          : 'An unexpected error occurred while applying changes'
      );
    } finally {
      setIsApplying(false);
    }
  };

  const completedSteps = WorkflowManager.getCompletedSteps();
  const canOrganize = selectedFiles.length > 0; // Always allow if files are selected
  const shouldShowWarning = !hasApiKey && !forceEnable && !isCheckingApiKey;

  return (
    <div className={`space-y-6 ${className}`}>
      {/* API Key Status */}
      {shouldShowWarning && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <ExclamationTriangleIcon className="w-5 h-5 text-yellow-600 mr-2" />
              <div>
                <h4 className="text-sm font-medium text-yellow-800">API Key Required</h4>
                <p className="text-sm text-yellow-700 mt-1">
                  OpenAI API key not configured. Please add your API key in the settings to use AI features.
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setForceEnable(true)}
                className="px-3 py-1 text-xs font-medium text-orange-700 bg-orange-100 hover:bg-orange-200 rounded-md transition-colors"
              >
                Try Anyway
              </button>
              <button
                onClick={checkApiKey}
                className="px-3 py-1 text-xs font-medium text-yellow-700 bg-yellow-100 hover:bg-yellow-200 rounded-md transition-colors"
              >
                Retry Check
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Checking API Key Status */}
      {isCheckingApiKey && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-center">
            <div className="animate-spin w-5 h-5 border-2 border-blue-600 border-t-transparent rounded-full mr-2"></div>
            <div>
              <h4 className="text-sm font-medium text-blue-800">Checking API Key...</h4>
              <p className="text-sm text-blue-700 mt-1">Verifying OpenAI API key configuration...</p>
            </div>
          </div>
        </div>
      )}

      {/* API Key Success Status */}
      {hasApiKey && !isCheckingApiKey && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-4">
          <div className="flex items-center">
            <CheckCircleIcon className="w-5 h-5 text-green-600 mr-2" />
            <div>
              <h4 className="text-sm font-medium text-green-800">API Key Configured</h4>
              <p className="text-sm text-green-700">OpenAI API key is properly configured and ready for AI features.</p>
            </div>
          </div>
        </div>
      )}

      {/* Auto-Organize Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center">
              <SparklesIcon className="w-6 h-6 text-blue-600 mr-3" />
              <div>
                <h3 className="text-lg font-semibold text-gray-900">AI Auto-Organize</h3>
                <p className="text-sm text-gray-600">
                  Let AI intelligently group your {selectedFiles.length} selected files
                </p>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              {!hasApiKey && (
                <button
                  onClick={checkApiKey}
                  disabled={isCheckingApiKey}
                  className="px-3 py-1 text-xs font-medium text-blue-600 bg-blue-100 hover:bg-blue-200 rounded-md transition-colors disabled:opacity-50"
                  title="Refresh API key status"
                >
                  {isCheckingApiKey ? 'Checking...' : 'Check API Key'}
                </button>
              )}
              <button
                onClick={handleAutoOrganize}
                disabled={!canOrganize || isProcessing}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  canOrganize && !isProcessing
                    ? hasApiKey 
                      ? 'bg-blue-600 text-white hover:bg-blue-700'
                      : 'bg-yellow-600 text-white hover:bg-yellow-700'
                    : 'bg-gray-200 text-gray-500 cursor-not-allowed'
                }`}
                title={!hasApiKey ? 'API key may not be configured, but you can still try' : ''}
              >
                {isProcessing ? (
                  <div className="flex items-center">
                    <div className="animate-spin w-4 h-4 border-2 border-white border-t-transparent rounded-full mr-2"></div>
                    Processing...
                  </div>
                ) : (
                  <div className="flex items-center">
                    {!hasApiKey && <ExclamationTriangleIcon className="w-4 h-4 mr-2" />}
                    Start Auto-Organize
                  </div>
                )}
              </button>
            </div>
          </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3 mb-4">
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}

        {/* Progress Indicator */}
        {isProcessing && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
            <div className="flex items-center">
              <div className="animate-spin w-5 h-5 border-2 border-blue-600 border-t-transparent rounded-full mr-3"></div>
              <div>
                <p className="text-sm font-medium text-blue-800">Analyzing your files...</p>
                <p className="text-xs text-blue-600">AI is creating smart groups based on file types, names, and content</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Results */}
      {groups.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <div className="flex items-center mb-4">
            <CheckCircleIcon className="w-6 h-6 text-green-600 mr-3" />
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Groups Created</h3>
              <p className="text-sm text-gray-600">
                AI created {groups.length} groups for your files
              </p>
            </div>
          </div>

          <div className="space-y-3 mb-6">
            {groups.map((group, _index) => (
              <div key={group.id} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <div className="flex items-center mb-2">
                      <FolderIcon className="w-5 h-5 text-blue-600 mr-2" />
                      <h4 className="font-medium text-gray-900">{group.name}</h4>
                      <span className="ml-2 text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                        {group.files.length} files
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">{group.description}</p>
                    <p className="text-xs text-gray-500 italic">{group.reasoning}</p>
                  </div>
                  <div className="flex-shrink-0 ml-4">
                    <div className="text-xs text-gray-500">
                      Confidence: {Math.round(group.confidence * 100)}%
                    </div>
                  </div>
                </div>
                
                {/* File List */}
                <div className="mt-3 pt-3 border-t border-gray-100">
                  <details className="group">
                    <summary className="cursor-pointer text-sm font-medium text-gray-700 hover:text-blue-600 transition-colors flex items-center">
                      <ArrowRightIcon className="w-4 h-4 mr-1 transition-transform group-open:rotate-90" />
                      View {group.files.length} file{group.files.length !== 1 ? 's' : ''}
                    </summary>
                    <div className="mt-2 space-y-1 ml-5">
                      {group.files.map((file: any, idx: number) => (
                        <div key={idx} className="text-xs text-gray-600 py-1 flex items-center">
                          <span className="w-2 h-2 bg-blue-400 rounded-full mr-2"></span>
                          <span className="font-mono">{file.name}</span>
                          {file.size && (
                            <span className="ml-2 text-gray-400">
                              ({(file.size / 1024).toFixed(1)} KB)
                            </span>
                          )}
                        </div>
                      ))}
                    </div>
                  </details>
                </div>
              </div>
            ))}
          </div>

          {/* Next Steps */}
          <div className="border-t border-gray-200 pt-4">
            <h4 className="text-sm font-medium text-gray-900 mb-3">What's Next?</h4>
            
            {applySuccess && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-3">
                <div className="flex items-center">
                  <CheckCircleIcon className="w-5 h-5 text-green-600 mr-2" />
                  <p className="text-sm text-green-700">Files successfully organized!</p>
                </div>
              </div>
            )}
            
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <NextStepButton
                title="Review Groups"
                description="Check and modify AI suggestions"
                onClick={() => {
                  WorkflowManager.markStepCompleted('review');
                  window.location.hash = '/analysis';
                }}
                isCompleted={completedSteps.includes('review')}
              />
              <button
                onClick={handleApplyChanges}
                disabled={isApplying || applySuccess}
                className={`text-left p-4 rounded-lg border-2 transition-all ${
                  applySuccess
                    ? 'border-green-300 bg-green-50'
                    : isApplying
                    ? 'border-blue-300 bg-blue-50'
                    : 'border-gray-200 bg-white hover:border-blue-300 hover:bg-blue-50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <h5 className="font-medium text-gray-900 mb-1">Apply Changes</h5>
                    <p className="text-sm text-gray-600">Move files to organized folders</p>
                  </div>
                  {applySuccess ? (
                    <CheckCircleIcon className="w-5 h-5 text-green-600" />
                  ) : isApplying ? (
                    <div className="animate-spin w-5 h-5 border-2 border-blue-600 border-t-transparent rounded-full"></div>
                  ) : (
                    <ArrowRightIcon className="w-5 h-5 text-gray-400" />
                  )}
                </div>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AutoOrganizer;