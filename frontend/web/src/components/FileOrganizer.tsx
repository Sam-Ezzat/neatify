import React, { useState, useCallback } from 'react';
import { DndProvider } from 'react-dnd';
import { HTML5Backend } from 'react-dnd-html5-backend';
import FileBrowser from './FileBrowser';
import GroupVisualization from './GroupVisualization';

interface FileItem {
  name: string;
  path: string;
  type: 'file' | 'directory';
  size?: number;
  modified?: string;
  extension?: string;
}

interface GroupItem {
  id: string;
  name: string;
  description: string;
  files: FileItem[];
  color: string;
}

const FileOrganizer: React.FC = () => {
  const [currentPath, setCurrentPath] = useState('/');
  const [selectedFiles, setSelectedFiles] = useState<FileItem[]>([]);
  const [groups, setGroups] = useState<GroupItem[]>([]);
  const [activeTab, setActiveTab] = useState<'browse' | 'organize'>('browse');

  const generateGroupColor = () => {
    const colors = [
      '#3B82F6', '#EF4444', '#10B981', '#F59E0B',
      '#8B5CF6', '#EC4899', '#06B6D4', '#84CC16'
    ];
    return colors[Math.floor(Math.random() * colors.length)];
  };

  const handleCreateGroup = useCallback((name: string, description: string) => {
    const newGroup: GroupItem = {
      id: Date.now().toString(),
      name,
      description,
      files: [],
      color: generateGroupColor(),
    };
    setGroups(prev => [...prev, newGroup]);
  }, []);

  const handleGroupUpdate = useCallback((groupId: string, files: FileItem[]) => {
    setGroups(prev =>
      prev.map(group =>
        group.id === groupId ? { ...group, files } : group
      )
    );
  }, []);

  const handleDeleteGroup = useCallback((groupId: string) => {
    setGroups(prev => prev.filter(group => group.id !== groupId));
  }, []);

  const handleOrganizeSelected = () => {
    if (selectedFiles.length === 0) return;
    
    // Create a new group with selected files
    const groupName = `Group ${groups.length + 1}`;
    const newGroup: GroupItem = {
      id: Date.now().toString(),
      name: groupName,
      description: `Auto-created group with ${selectedFiles.length} files`,
      files: [...selectedFiles],
      color: generateGroupColor(),
    };
    
    setGroups(prev => [...prev, newGroup]);
    setSelectedFiles([]);
    setActiveTab('organize');
  };

  const handleMoveToGroup = (groupId: string) => {
    if (selectedFiles.length === 0) return;
    
    setGroups(prev =>
      prev.map(group => {
        if (group.id === groupId) {
          // Add selected files to this group (avoiding duplicates)
          const existingPaths = new Set(group.files.map(f => f.path));
          const newFiles = selectedFiles.filter(f => !existingPaths.has(f.path));
          return { ...group, files: [...group.files, ...newFiles] };
        }
        return group;
      })
    );
    
    setSelectedFiles([]);
  };

  return (
    <DndProvider backend={HTML5Backend}>
      <div className="space-y-6">
        {/* Header with Tabs */}
        <div className="bg-white rounded-lg shadow">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex">
              <button
                onClick={() => setActiveTab('browse')}
                className={`py-2 px-4 border-b-2 font-medium text-sm ${
                  activeTab === 'browse'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Browse Files
              </button>
              <button
                onClick={() => setActiveTab('organize')}
                className={`py-2 px-4 border-b-2 font-medium text-sm ${
                  activeTab === 'organize'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                Organize Groups ({groups.length})
              </button>
            </nav>
          </div>

          {/* Action Bar */}
          {selectedFiles.length > 0 && (
            <div className="p-4 bg-blue-50 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <span className="text-sm text-blue-700">
                  {selectedFiles.length} file(s) selected
                </span>
                <div className="space-x-2">
                  {groups.length > 0 && (
                    <div className="inline-flex items-center space-x-2">
                      <span className="text-sm text-blue-700">Add to:</span>
                      {groups.map(group => (
                        <button
                          key={group.id}
                          onClick={() => handleMoveToGroup(group.id)}
                          className="px-3 py-1 text-xs bg-white border border-blue-300 text-blue-700 rounded hover:bg-blue-50"
                          style={{ borderColor: group.color }}
                        >
                          {group.name}
                        </button>
                      ))}
                    </div>
                  )}
                  <button
                    onClick={handleOrganizeSelected}
                    className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 text-sm"
                  >
                    Create New Group
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Content */}
        {activeTab === 'browse' ? (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <FileBrowser
                currentPath={currentPath}
                onPathChange={setCurrentPath}
                onFileSelect={setSelectedFiles}
                selectedFiles={selectedFiles}
              />
            </div>
            <div className="space-y-4">
              {/* Quick Stats */}
              <div className="bg-white rounded-lg shadow p-4">
                <h3 className="font-medium text-gray-900 mb-3">Quick Stats</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Selected Files:</span>
                    <span className="font-medium">{selectedFiles.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total Groups:</span>
                    <span className="font-medium">{groups.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Current Path:</span>
                    <span className="font-mono text-xs truncate max-w-24" title={currentPath}>
                      {currentPath}
                    </span>
                  </div>
                </div>
              </div>

              {/* Recent Groups */}
              {groups.length > 0 && (
                <div className="bg-white rounded-lg shadow p-4">
                  <h3 className="font-medium text-gray-900 mb-3">Recent Groups</h3>
                  <div className="space-y-2">
                    {groups.slice(-3).map(group => (
                      <div key={group.id} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                        <div className="flex items-center space-x-2">
                          <div 
                            className="w-3 h-3 rounded-full"
                            style={{ backgroundColor: group.color }}
                          ></div>
                          <span className="text-sm font-medium truncate">{group.name}</span>
                        </div>
                        <span className="text-xs text-gray-500">{group.files.length} files</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          <GroupVisualization
            groups={groups}
            onGroupUpdate={handleGroupUpdate}
            onCreateGroup={handleCreateGroup}
            onDeleteGroup={handleDeleteGroup}
          />
        )}
      </div>
    </DndProvider>
  );
};

export default FileOrganizer;