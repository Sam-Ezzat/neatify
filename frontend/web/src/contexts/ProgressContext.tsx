import React, { createContext, useContext, useState, useCallback } from 'react';
import type { ReactNode } from 'react';
import useWebSocket from '../hooks/useWebSocket';

interface ProgressUpdate {
  type: string;
  scan_id: string;
  progress: number;
  status: string;
  message?: string;
  current_item?: string;
  timestamp: string;
}

interface ScanProgress {
  [scanId: string]: {
    progress: number;
    status: string;
    message?: string;
    current_item?: string;
    last_update: string;
  };
}

interface ProgressContextType {
  scanProgress: ScanProgress;
  isWebSocketConnected: boolean;
  connectionStatus: string;
  clearProgress: (scanId: string) => void;
  clearAllProgress: () => void;
}

const ProgressContext = createContext<ProgressContextType | undefined>(undefined);

interface ProgressProviderProps {
  children: ReactNode;
  websocketUrl?: string;
}

export const ProgressProvider: React.FC<ProgressProviderProps> = ({ 
  children, 
  websocketUrl = 'ws://localhost:8000/ws' 
}) => {
  const [scanProgress, setScanProgress] = useState<ScanProgress>({});

  const handleProgressUpdate = useCallback((update: ProgressUpdate) => {
    console.log('Progress update received:', update);
    
    setScanProgress(prev => ({
      ...prev,
      [update.scan_id]: {
        progress: update.progress,
        status: update.status,
        message: update.message,
        current_item: update.current_item,
        last_update: update.timestamp,
      }
    }));
  }, []);

  const handleWebSocketConnect = useCallback(() => {
    console.log('WebSocket connected for progress tracking');
  }, []);

  const handleWebSocketDisconnect = useCallback(() => {
    console.log('WebSocket disconnected from progress tracking');
  }, []);

  const handleWebSocketError = useCallback((error: Event) => {
    console.error('WebSocket error in progress tracking:', error);
  }, []);

  const { isConnected, connectionStatus } = useWebSocket({
    url: websocketUrl,
    onProgress: handleProgressUpdate,
    onConnect: handleWebSocketConnect,
    onDisconnect: handleWebSocketDisconnect,
    onError: handleWebSocketError,
    reconnectAttempts: 5,
    reconnectInterval: 3000,
  });

  const clearProgress = useCallback((scanId: string) => {
    setScanProgress(prev => {
      const newProgress = { ...prev };
      delete newProgress[scanId];
      return newProgress;
    });
  }, []);

  const clearAllProgress = useCallback(() => {
    setScanProgress({});
  }, []);

  const contextValue: ProgressContextType = {
    scanProgress,
    isWebSocketConnected: isConnected,
    connectionStatus,
    clearProgress,
    clearAllProgress,
  };

  return (
    <ProgressContext.Provider value={contextValue}>
      {children}
    </ProgressContext.Provider>
  );
};

export const useProgress = (): ProgressContextType => {
  const context = useContext(ProgressContext);
  if (!context) {
    throw new Error('useProgress must be used within a ProgressProvider');
  }
  return context;
};

export default ProgressProvider;