import React, { useState, useEffect } from 'react';
import { FolderIcon, DocumentIcon, DocumentTextIcon, PhotoIcon, MusicalNoteIcon, FilmIcon, CodeBracketIcon, ArchiveBoxIcon } from '@heroicons/react/24/outline';

interface FileItem {
  name: string;
  path: string;
  type: 'file' | 'directory';
  size?: number;
  modified?: string;
  extension?: string;
}

interface FileBrowserProps {
  currentPath: string;
  onPathChange: (path: string) => void;
  onFileSelect: (files: FileItem[]) => void;
  selectedFiles: FileItem[];
  allowFolderSelection?: boolean;
  recentScans?: string[];
}

const FileBrowser: React.FC<FileBrowserProps> = ({
  currentPath,
  onPathChange,
  onFileSelect,
  selectedFiles,
  allowFolderSelection = false,
  recentScans = []
}) => {
  const [files, setFiles] = useState<FileItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const getFileIcon = (file: FileItem) => {
    if (file.type === 'directory') {
      return <FolderIcon className="w-5 h-5 text-blue-500" />;
    }

    const ext = file.extension?.toLowerCase();
    switch (ext) {
      case 'pdf':
      case 'doc':
      case 'docx':
      case 'txt':
        return <DocumentTextIcon className="w-5 h-5 text-red-500" />;
      case 'jpg':
      case 'jpeg':
      case 'png':
      case 'gif':
      case 'svg':
      case 'webp':
        return <PhotoIcon className="w-5 h-5 text-green-500" />;
      case 'mp3':
      case 'wav':
      case 'flac':
      case 'aac':
        return <MusicalNoteIcon className="w-5 h-5 text-purple-500" />;
      case 'mp4':
      case 'avi':
      case 'mkv':
      case 'mov':
        return <FilmIcon className="w-5 h-5 text-orange-500" />;
      case 'js':
      case 'ts':
      case 'jsx':
      case 'tsx':
      case 'py':
      case 'html':
      case 'css':
      case 'json':
        return <CodeBracketIcon className="w-5 h-5 text-indigo-500" />;
      case 'zip':
      case 'rar':
      case '7z':
      case 'tar':
        return <ArchiveBoxIcon className="w-5 h-5 text-yellow-500" />;
      default:
        return <DocumentIcon className="w-5 h-5 text-gray-500" />;
    }
  };

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return '';
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return '';
    return new Date(dateString).toLocaleDateString();
  };

  const loadFiles = async (path: string) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`http://localhost:8000/api/files/browse?path=${encodeURIComponent(path)}`);
      if (!response.ok) {
        throw new Error('Failed to load files');
      }
      const data = await response.json();
      setFiles(data.files || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load files');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFiles(currentPath);
  }, [currentPath]);

  // Keyboard shortcut for Select All (Ctrl+A)
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.ctrlKey && event.key === 'a' && getSelectableFilesCount() > 0) {
        event.preventDefault();
        if (areAllSelectableFilesSelected()) {
          handleDeselectAll();
        } else {
          handleSelectAll();
        }
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [files, selectedFiles, allowFolderSelection]);

  const handleFileClick = (file: FileItem) => {
    if (file.type === 'directory' && !allowFolderSelection) {
      // Navigate into directory if folder selection is disabled
      onPathChange(file.path);
    } else {
      // Select/deselect file or folder
      const isSelected = selectedFiles.some(f => f.path === file.path);
      if (isSelected) {
        onFileSelect(selectedFiles.filter(f => f.path !== file.path));
      } else {
        onFileSelect([...selectedFiles, file]);
      }
    }
  };

  const handleDirectoryNavigate = (file: FileItem) => {
    if (file.type === 'directory') {
      onPathChange(file.path);
    }
  };

  const handleSelectAll = () => {
    const selectableFiles = files.filter(file => 
      file.type === 'file' || allowFolderSelection
    );
    onFileSelect(selectableFiles);
  };

  const handleDeselectAll = () => {
    onFileSelect([]);
  };

  const areAllSelectableFilesSelected = () => {
    const selectableFiles = files.filter(file => 
      file.type === 'file' || allowFolderSelection
    );
    return selectableFiles.length > 0 && 
           selectableFiles.every(file => 
             selectedFiles.some(selected => selected.path === file.path)
           );
  };

  const getSelectableFilesCount = () => {
    return files.filter(file => 
      file.type === 'file' || allowFolderSelection
    ).length;
  };

  const handleParentDirectory = () => {
    const parentPath = currentPath.split('/').slice(0, -1).join('/') || '/';
    onPathChange(parentPath);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-red-500 text-center p-4">
        <p>Error: {error}</p>
        <button
          onClick={() => loadFiles(currentPath)}
          className="mt-2 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      {/* Recent Scans Section */}
      {recentScans && recentScans.length > 0 && (
        <div className="mb-6 p-4 bg-blue-50 rounded-lg">
          <h4 className="font-medium text-blue-900 mb-3">Recent Scanned Paths</h4>
          <div className="space-y-2">
            {recentScans.map((scanPath, index) => (
              <button
                key={index}
                onClick={() => onPathChange(scanPath)}
                className="w-full text-left px-3 py-2 bg-blue-100 hover:bg-blue-200 rounded text-sm font-mono text-blue-800 transition-colors"
              >
                📁 {scanPath}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Breadcrumb */}
      <div className="flex items-center mb-4 text-sm text-gray-600">
        <span className="font-medium">Current Path:</span>
        <span className="ml-2 font-mono bg-gray-100 px-2 py-1 rounded">
          {currentPath}
        </span>
        {currentPath !== '/' && (
          <button
            onClick={handleParentDirectory}
            className="ml-4 px-2 py-1 bg-gray-200 hover:bg-gray-300 rounded text-xs"
          >
            ← Parent
          </button>
        )}
      </div>

      {/* Selected Files Count */}
      {selectedFiles.length > 0 && (
        <div className="mb-4 p-2 bg-blue-50 rounded">
          <span className="text-sm text-blue-700">
            {selectedFiles.length} file(s) selected
          </span>
          <button
            onClick={() => onFileSelect([])}
            className="ml-2 text-xs text-blue-600 hover:text-blue-800"
          >
            Clear Selection
          </button>
        </div>
      )}

      {/* Selection Controls */}
      {getSelectableFilesCount() > 0 && (
        <div className="mb-4 flex items-center justify-between p-3 bg-gray-50 rounded-lg border">
          <div className="flex items-center space-x-4">
            <span className="text-sm font-medium text-gray-700">
              {getSelectableFilesCount()} selectable item(s)
            </span>
            {selectedFiles.length > 0 && (
              <span className="text-xs text-blue-600">
                {selectedFiles.length} selected
              </span>
            )}
            <span className="text-xs text-gray-500 hidden sm:inline">
              Tip: Press Ctrl+A to select all
            </span>
          </div>
          <div className="flex items-center space-x-2">
            {!areAllSelectableFilesSelected() ? (
              <button
                onClick={handleSelectAll}
                className="px-3 py-1 text-xs font-medium text-blue-600 bg-blue-100 hover:bg-blue-200 rounded-md transition-colors"
                title="Select all files (Ctrl+A)"
              >
                Select All
              </button>
            ) : (
              <button
                onClick={handleDeselectAll}
                className="px-3 py-1 text-xs font-medium text-gray-600 bg-gray-200 hover:bg-gray-300 rounded-md transition-colors"
                title="Deselect all files (Ctrl+A)"
              >
                Deselect All
              </button>
            )}
          </div>
        </div>
      )}

      {/* File List */}
      <div className="space-y-1 max-h-96 overflow-y-auto">
        {files.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            No files found in this directory
          </div>
        ) : (
          <>
            {/* Master Checkbox Header */}
            {getSelectableFilesCount() > 0 && (
              <div className="flex items-center p-2 bg-gray-100 rounded-t border-b border-gray-200 sticky top-0">
                <div className="flex-shrink-0 mr-3">
                  <input
                    type="checkbox"
                    checked={areAllSelectableFilesSelected()}
                    onChange={areAllSelectableFilesSelected() ? handleDeselectAll : handleSelectAll}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                </div>
                <div className="flex-1 text-sm font-medium text-gray-700">
                  {areAllSelectableFilesSelected() 
                    ? `All ${getSelectableFilesCount()} items selected` 
                    : `Select all ${getSelectableFilesCount()} items`
                  }
                </div>
              </div>
            )}
            
            {files.map((file, index) => {
            const isSelected = selectedFiles.some(f => f.path === file.path);
            const canSelect = file.type === 'file' || allowFolderSelection;
            
            return (
              <div
                key={index}
                className={`flex items-center p-2 rounded transition-colors ${
                  isSelected
                    ? 'bg-blue-100 border border-blue-300'
                    : canSelect
                    ? 'hover:bg-gray-50 cursor-pointer'
                    : 'hover:bg-gray-50'
                }`}
              >
                <div className="flex-shrink-0 mr-3">
                  {getFileIcon(file)}
                </div>
                <div 
                  className="flex-1 min-w-0 cursor-pointer"
                  onClick={() => handleFileClick(file)}
                >
                  <div className="text-sm font-medium text-gray-900 truncate flex items-center">
                    {file.name}
                    {file.type === 'directory' && allowFolderSelection && (
                      <span className="ml-2 text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                        Folder
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-gray-500">
                    {file.type === 'file' && (
                      <>
                        {formatFileSize(file.size)}
                        {file.modified && ` • ${formatDate(file.modified)}`}
                      </>
                    )}
                    {file.type === 'directory' && (
                      <>Directory • {formatDate(file.modified)}</>
                    )}
                  </div>
                </div>
                
                {/* Navigation button for directories */}
                {file.type === 'directory' && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDirectoryNavigate(file);
                    }}
                    className="flex-shrink-0 ml-2 p-1 text-blue-600 hover:text-blue-800 hover:bg-blue-50 rounded"
                    title="Navigate into folder"
                  >
                    →
                  </button>
                )}
                
                {/* Selection checkbox */}
                {canSelect && (
                  <div className="flex-shrink-0 ml-2">
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => handleFileClick(file)}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                      onClick={(e) => e.stopPropagation()}
                    />
                  </div>
                )}
              </div>
            );
          })}
          </>
        )}
      </div>
    </div>
  );
};

export default FileBrowser;