import React from 'react';
import { CheckCircleIcon, XCircleIcon, ActivityIcon, AlertCircleIcon } from 'lucide-react';
import { useProgress } from '../contexts/ProgressContext';

interface ProgressBarProps {
  scanId: string;
  className?: string;
  showDetails?: boolean;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ 
  scanId, 
  className = '', 
  showDetails = true 
}) => {
  const { scanProgress } = useProgress();
  const progress = scanProgress[scanId];

  if (!progress) {
    return null;
  }

  const getStatusIcon = () => {
    switch (progress.status) {
      case 'completed':
        return <CheckCircleIcon className="h-4 w-4 text-green-500" />;
      case 'failed':
        return <XCircleIcon className="h-4 w-4 text-red-500" />;
      case 'scanning':
      case 'analyzing':
        return <ActivityIcon className="h-4 w-4 text-blue-500 animate-spin" />;
      default:
        return <AlertCircleIcon className="h-4 w-4 text-yellow-500" />;
    }
  };

  const getStatusColor = () => {
    switch (progress.status) {
      case 'completed':
        return 'bg-green-500';
      case 'failed':
        return 'bg-red-500';
      case 'scanning':
      case 'analyzing':
        return 'bg-blue-500';
      default:
        return 'bg-yellow-500';
    }
  };

  const getProgressText = () => {
    if (progress.progress >= 100) {
      return 'Complete';
    }
    return `${Math.round(progress.progress)}%`;
  };

  return (
    <div className={`space-y-2 ${className}`}>
      {/* Progress Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          {getStatusIcon()}
          <span className="text-sm font-medium text-gray-700 capitalize">
            {progress.status}
          </span>
        </div>
        <span className="text-sm font-medium text-gray-600">
          {getProgressText()}
        </span>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-gray-200 rounded-full h-2 sm:h-2.5">
        <div
          className={`h-2 sm:h-2.5 rounded-full transition-all duration-300 ease-out ${getStatusColor()}`}
          style={{ width: `${Math.min(progress.progress, 100)}%` }}
        />
      </div>

      {/* Progress Details */}
      {showDetails && (progress.message || progress.current_item) && (
        <div className="space-y-1">
          {progress.message && (
            <p className="text-xs sm:text-sm text-gray-600">
              {progress.message}
            </p>
          )}
          {progress.current_item && (
            <p className="text-xs text-gray-500 truncate">
              <span className="font-medium">Current:</span> {progress.current_item}
            </p>
          )}
        </div>
      )}

      {/* Last Update Time */}
      {showDetails && progress.last_update && (
        <p className="text-xs text-gray-400">
          Last updated: {new Date(progress.last_update).toLocaleTimeString()}
        </p>
      )}
    </div>
  );
};

interface ConnectionStatusProps {
  className?: string;
}

export const ConnectionStatus: React.FC<ConnectionStatusProps> = ({ className = '' }) => {
  const { isWebSocketConnected, connectionStatus } = useProgress();

  const getStatusColor = () => {
    switch (connectionStatus) {
      case 'connected':
        return 'bg-green-500';
      case 'connecting':
        return 'bg-yellow-500 animate-pulse';
      case 'disconnected':
        return 'bg-gray-400';
      case 'error':
        return 'bg-red-500';
      default:
        return 'bg-gray-400';
    }
  };

  const getStatusText = () => {
    switch (connectionStatus) {
      case 'connected':
        return 'Live Updates Active';
      case 'connecting':
        return 'Connecting...';
      case 'disconnected':
        return 'Offline';
      case 'error':
        return 'Connection Error';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      <div className={`h-2 w-2 rounded-full ${getStatusColor()}`} />
      <span className="text-xs sm:text-sm text-gray-600">
        {getStatusText()}
      </span>
    </div>
  );
};

export default ProgressBar;