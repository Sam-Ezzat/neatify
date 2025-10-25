import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import axios from 'axios';
import { 
  FolderIcon, 
  SearchIcon, 
  SettingsIcon, 
  ActivityIcon,
  FileTextIcon,
  BrainIcon,
  FolderOpenIcon
} from 'lucide-react';
import { ResponsiveLayout, Container, ResponsiveGrid } from './components/ResponsiveLayout';
import { LoadingState } from './components/LoadingSpinner';
import { ProgressProvider, useProgress } from './contexts/ProgressContext';
import { ProgressBar, ConnectionStatus } from './components/ProgressBar';
import FileOrganizer from './components/FileOrganizer';
import AIFeaturesDashboard from './components/AIFeaturesDashboard';
import SettingsPanel from './components/SettingsPanel';
import WorkflowGuide from './components/WorkflowGuide';
import FileBrowser from './components/FileBrowser';
import NextStepButton from './components/NextStepButton';
import AutoOrganizer from './components/AutoOrganizer';

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Types
interface ScanStatus {
  scan_id: string;
  status: string;
  progress: number;
  path: string;
  total_items?: number;
  has_results: boolean;
  has_analysis: boolean;
}

interface AIStatus {
  embeddings_available: boolean;
  gpt_available: boolean;
  image_analysis_available: boolean;
  models_loaded: boolean;
  api_key_configured: boolean;
}

// Main Layout Component with Navigation
const MainLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const location = useLocation();
  const [aiStatus, setAiStatus] = useState<AIStatus | null>(null);

  // Load AI status
  useEffect(() => {
    const fetchAIStatus = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/ai/status`);
        setAiStatus(response.data);
      } catch (error) {
        console.error('Failed to fetch AI status:', error);
      }
    };

    fetchAIStatus();
  }, []);

  const navigation = [
    { name: 'Dashboard', href: '/', icon: ActivityIcon },
    { name: 'File Manager', href: '/files', icon: FolderOpenIcon },
    { name: 'Analysis', href: '/analysis', icon: BrainIcon },
    { name: 'Settings', href: '/settings', icon: SettingsIcon },
  ];

  return (
    <ResponsiveLayout>
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
        <Container>
          <div className="flex justify-between items-center py-3 sm:py-4">
            <div className="flex items-center">
              <BrainIcon className="h-6 w-6 sm:h-8 sm:w-8 text-blue-600 mr-2 sm:mr-3" />
              <div className="flex flex-col sm:flex-row sm:items-center">
                <h1 className="text-lg sm:text-2xl font-bold text-gray-900">Neatify</h1>
                <span className="text-xs sm:text-sm text-gray-500 sm:ml-2">AI Folder Organizer</span>
              </div>
            </div>
            <div className="flex items-center space-x-2 sm:space-x-4">
              <ConnectionStatus />
              <AIStatusIndicator status={aiStatus} />
            </div>
          </div>
          
          {/* Navigation */}
          <nav className="border-t border-gray-200 -mx-4 sm:-mx-6">
            <div className="flex space-x-8 px-4 sm:px-6">
              {navigation.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.href;
                return (
                  <Link
                    key={item.name}
                    to={item.href}
                    className={`flex items-center space-x-2 py-3 text-sm font-medium border-b-2 transition-colors ${
                      isActive
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                    <span className="hidden sm:inline">{item.name}</span>
                  </Link>
                );
              })}
            </div>
          </nav>
        </Container>
      </header>

      {/* Main Content */}
      <main className="py-4 sm:py-6 lg:py-8">
        <Container>
          {children}
        </Container>
      </main>
    </ResponsiveLayout>
  );
};

// Main Dashboard Component
const Dashboard: React.FC = () => {
  const [scans, setScans] = useState<ScanStatus[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [currentScan, setCurrentScan] = useState<string>('');
  const [scanPath, setScanPath] = useState<string>('');
  const [completedSteps, setCompletedSteps] = useState<string[]>([]);
  
  // Use progress context for real-time updates
  const { scanProgress, clearProgress } = useProgress();

  // Fetch initial data
  useEffect(() => {
    fetchScans();
    loadCompletedSteps();
  }, []);

  const loadCompletedSteps = () => {
    // Load completed steps from localStorage
    const saved = localStorage.getItem('neatify_completed_steps');
    if (saved) {
      setCompletedSteps(JSON.parse(saved));
    }
  };

  const updateCompletedSteps = (step: string) => {
    const updated = [...completedSteps];
    if (!updated.includes(step)) {
      updated.push(step);
      setCompletedSteps(updated);
      localStorage.setItem('neatify_completed_steps', JSON.stringify(updated));
    }
  };

  const handleWorkflowNavigate = (route: string) => {
    // Update completed steps based on navigation
    if (route === '/files' && scanPath) {
      updateCompletedSteps('scan');
    }
    // Navigate using window location for now (can be improved with router navigation)
    window.location.hash = route;
  };

  // Fetch initial data
  useEffect(() => {
    fetchScans();
  }, []);

  const fetchScans = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/scans`);
      setScans(response.data.scans || []);
    } catch (error) {
      console.error('Error fetching scans:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const startScan = async () => {
    if (!scanPath.trim()) return;
    
    try {
      const response = await axios.post(`${API_BASE_URL}/api/scan`, {
        path: scanPath,
        enable_ai: true,
        use_gpt_naming: true
      });
      
      setCurrentScan(response.data.scan_id);
      updateCompletedSteps('scan'); // Mark scan step as completed
      setScanPath('');
      
      // Refresh scans list after a short delay to show the new scan
      setTimeout(() => {
        fetchScans();
      }, 1000);
      
    } catch (error) {
      console.error('Error starting scan:', error);
    }
  };

  const handleClearProgress = (scanId: string) => {
    clearProgress(scanId);
    setCurrentScan('');
  };

  if (isLoading) {
    return <LoadingState message="Loading Neatify Dashboard..." fullScreen />;
  }

  return (
    <>
      {/* Quick Start Section */}
      <div className="card mb-6 sm:mb-8">
        <h2 className="text-lg sm:text-xl font-semibold text-gray-900 mb-3 sm:mb-4">Start New Scan</h2>
        <div className="flex flex-col sm:flex-row space-y-3 sm:space-y-0 sm:space-x-4">
          <input
            type="text"
            value={scanPath}
            onChange={(e) => setScanPath(e.target.value)}
            placeholder="Enter folder path to scan (e.g., C:\Users\Documents)"
            className="input-field flex-1"
          />
          <button
            onClick={startScan}
            disabled={!scanPath.trim()}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
          >
            <SearchIcon className="h-3 w-3 sm:h-4 sm:w-4 mr-2 inline" />
            Start Scan
          </button>
        </div>
        {currentScan && (
          <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
            <div className="flex items-center justify-between mb-2">
              <p className="text-xs sm:text-sm text-blue-800">
                Scan started: <span className="font-mono break-all">{currentScan}</span>
              </p>
              <button
                onClick={() => handleClearProgress(currentScan)}
                className="text-blue-600 hover:text-blue-800 text-xs"
              >
                ✕
              </button>
            </div>
            {scanProgress[currentScan] && (
              <ProgressBar scanId={currentScan} showDetails={true} />
            )}
          </div>
        )}
      </div>

      {/* Next Steps */}
      {completedSteps.includes('scan') && (
        <div className="card mb-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">What's Next?</h3>
          <ResponsiveGrid cols={{ base: 1, sm: 2, lg: 3 }} gap={4}>
            <NextStepButton
              title="Browse Files"
              description="Explore your scanned files and select what to organize"
              onClick={() => window.location.hash = '/files'}
              isCompleted={completedSteps.includes('files')}
            />
            <NextStepButton
              title="Auto-Organize"
              description="Let AI create smart groups for your files"
              onClick={() => window.location.hash = '/organize'}
              isCompleted={completedSteps.includes('organize')}
              disabled={!completedSteps.includes('files')}
            />
            <NextStepButton
              title="Review Results"
              description="Check AI suggestions and apply changes"
              onClick={() => window.location.hash = '/groups'}
              isCompleted={completedSteps.includes('review')}
              disabled={!completedSteps.includes('organize')}
            />
          </ResponsiveGrid>
        </div>
      )}

      {/* Main Dashboard Grid */}
      <ResponsiveGrid cols={{ base: 1, lg: 3 }} gap={6} className="sm:gap-8">
        {/* Workflow Guide */}
        <div className="lg:col-span-1">
          <WorkflowGuide 
            currentStep="scan"
            onNavigate={handleWorkflowNavigate}
            completedSteps={completedSteps}
          />
        </div>

        {/* Recent Scans */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-lg sm:text-xl font-semibold text-gray-900 mb-3 sm:mb-4">Recent Scans</h2>
            {scans.length === 0 ? (
              <div className="text-center py-6 sm:py-8 text-gray-500">
                <FolderIcon className="h-10 w-10 sm:h-12 sm:w-12 mx-auto mb-3 sm:mb-4 text-gray-300" />
                <p className="text-sm sm:text-base">No scans yet. Start your first scan above!</p>
              </div>
            ) : (
              <div className="space-y-3">
                {scans.slice(0, 5).map((scan) => (
                  <ScanCard key={scan.scan_id} scan={scan} />
                ))}
              </div>
            )}
          </div>
        </div>

        {/* AI Features Status */}
        <div className="lg:col-span-1">
          <div className="card">
            <h3 className="text-sm sm:text-base font-medium text-gray-900 mb-2 sm:mb-3">AI Features</h3>
            <div className="text-gray-500 text-sm">AI features available</div>
          </div>
        </div>
      </ResponsiveGrid>
    </>
  );
};

// File Manager Component
const FileManager: React.FC = () => {
  const [selectedFiles, setSelectedFiles] = useState<any[]>([]);
  const [currentPath, setCurrentPath] = useState<string>('/');
  
  // Get recent scan paths for quick access
  const [recentPaths, setRecentPaths] = useState<string[]>([]);
  const [aiGroups, setAiGroups] = useState<any[]>([]);

  useEffect(() => {
    // Load recent scan paths from localStorage or API
    const loadRecentPaths = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/scans`);
        const scans = response.data.scans || [];
        const paths = scans.map((scan: any) => scan.path).filter((path: any): path is string => 
          typeof path === 'string' && path.trim() !== ''
        );
        setRecentPaths([...new Set(paths)] as string[]);
      } catch (error) {
        console.error('Error loading recent paths:', error);
      }
    };
    loadRecentPaths();
  }, []);

  const handleFileSelection = (files: any[]) => {
    setSelectedFiles(files);
    // Update workflow completion
    const completed = JSON.parse(localStorage.getItem('neatify_completed_steps') || '[]');
    if (files.length > 0 && !completed.includes('files')) {
      completed.push('files');
      localStorage.setItem('neatify_completed_steps', JSON.stringify(completed));
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-gray-900">File Manager</h2>
        {selectedFiles.length > 0 && (
          <div className="text-sm text-blue-600">
            {selectedFiles.length} file{selectedFiles.length > 1 ? 's' : ''} selected
          </div>
        )}
      </div>
      
      <ResponsiveGrid cols={{ base: 1, lg: 4 }} gap={6}>
        {/* File Browser */}
        <div className="lg:col-span-3">
          <div className="card">
            <FileBrowser
              currentPath={currentPath}
              selectedFiles={selectedFiles}
              onPathChange={setCurrentPath}
              onFileSelect={handleFileSelection}
              allowFolderSelection={true}
              recentScans={recentPaths}
            />
          </div>
        </div>

        {/* Workflow Guide */}
        <div className="lg:col-span-1">
          <WorkflowGuide 
            currentStep="files"
            onNavigate={(route) => window.location.hash = route}
            completedSteps={JSON.parse(localStorage.getItem('neatify_completed_steps') || '[]')}
          />
        </div>
      </ResponsiveGrid>

      {/* File Organizer */}
      {selectedFiles.length > 0 && (
        <div className="space-y-6">
          {/* Auto-Organize with AI */}
          <AutoOrganizer
            selectedFiles={selectedFiles}
            onGroupsCreated={setAiGroups}
          />
          
          {/* Manual Organizer */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Manual Organization</h3>
            <FileOrganizer />
          </div>
        </div>
      )}
    </div>
  );
};

// Analysis Component
const Analysis: React.FC = () => {
  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-900 mb-6">AI Analysis & Configuration</h2>
      <AIFeaturesDashboard />
    </div>
  );
};

// Settings Component
const Settings: React.FC = () => {
  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-900 mb-6">Application Settings</h2>
      <SettingsPanel />
    </div>
  );
};

// AI Status Indicator Component
const AIStatusIndicator: React.FC<{ status: AIStatus | null }> = ({ status }) => {
  if (!status) return null;

  const isAIReady = status.embeddings_available && status.gpt_available;
  
  return (
    <div className="flex items-center space-x-1 sm:space-x-2">
      <div className={`h-1.5 w-1.5 sm:h-2 sm:w-2 rounded-full ${isAIReady ? 'bg-green-500' : 'bg-yellow-500'}`} />
      <span className="text-xs sm:text-sm text-gray-600 hidden sm:inline">
        AI {isAIReady ? 'Ready' : 'Limited'}
      </span>
    </div>
  );
};

// Scan Card Component
const ScanCard: React.FC<{ scan: ScanStatus }> = ({ scan }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-600 bg-green-50 border-green-200';
      case 'failed': return 'text-red-600 bg-red-50 border-red-200';
      case 'scanning': return 'text-blue-600 bg-blue-50 border-blue-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="border border-gray-200 rounded-lg p-3 sm:p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start sm:items-center justify-between mb-2 gap-2">
        <h3 className="font-medium text-gray-900 text-sm sm:text-base truncate flex-1 min-w-0">{scan.scan_id}</h3>
        <span className={`px-2 py-1 text-xs rounded-full border flex-shrink-0 ${getStatusColor(scan.status)}`}>
          {scan.status}
        </span>
      </div>
      <p className="text-xs sm:text-sm text-gray-600 truncate mb-2 break-all">{scan.path}</p>
      {scan.total_items && (
        <p className="text-xs text-gray-500 mb-2">{scan.total_items} items found</p>
      )}
      {scan.progress > 0 && scan.progress < 100 && (
        <div className="mt-2 mb-3">
          <div className="bg-gray-200 rounded-full h-1.5 sm:h-2">
            <div 
              className="bg-blue-600 h-1.5 sm:h-2 rounded-full transition-all duration-300"
              style={{ width: `${scan.progress}%` }}
            />
          </div>
        </div>
      )}
      <div className="flex items-center space-x-2 sm:space-x-3 mt-2 sm:mt-3">
        {scan.has_results && (
          <span className="inline-flex items-center text-xs text-green-600">
            <FileTextIcon className="h-2.5 w-2.5 sm:h-3 sm:w-3 mr-1" />
            <span className="hidden sm:inline">Results</span>
            <span className="sm:hidden">R</span>
          </span>
        )}
        {scan.has_analysis && (
          <span className="inline-flex items-center text-xs text-purple-600">
            <BrainIcon className="h-2.5 w-2.5 sm:h-3 sm:w-3 mr-1" />
            <span className="hidden sm:inline">Analysis</span>
            <span className="sm:hidden">A</span>
          </span>
        )}
      </div>
    </div>
  );
};

// Main App Component with WebSocket Integration and Routing
const App: React.FC = () => {
  return (
    <ProgressProvider websocketUrl="ws://localhost:8000/ws">
      <Router>
        <MainLayout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/files" element={<FileManager />} />
            <Route path="/analysis" element={<Analysis />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </MainLayout>
      </Router>
    </ProgressProvider>
  );
};

export default App;
