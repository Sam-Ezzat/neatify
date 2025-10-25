import React, { useState } from 'react';
import { useDrop } from 'react-dnd';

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

interface GroupVisualizationProps {
  groups: GroupItem[];
  onGroupUpdate: (groupId: string, files: FileItem[]) => void;
  onCreateGroup: (name: string, description: string) => void;
  onDeleteGroup: (groupId: string) => void;
}

const GroupVisualization: React.FC<GroupVisualizationProps> = ({
  groups,
  onGroupUpdate,
  onCreateGroup,
  onDeleteGroup
}) => {
  const [isCreating, setIsCreating] = useState(false);
  const [newGroupName, setNewGroupName] = useState('');
  const [newGroupDescription, setNewGroupDescription] = useState('');

  const handleCreateGroup = () => {
    if (newGroupName.trim()) {
      onCreateGroup(newGroupName.trim(), newGroupDescription.trim());
      setNewGroupName('');
      setNewGroupDescription('');
      setIsCreating(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold">File Groups</h3>
        <button
          onClick={() => setIsCreating(true)}
          className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 text-sm"
        >
          + New Group
        </button>
      </div>

      {/* Create New Group Form */}
      {isCreating && (
        <div className="mb-4 p-4 border border-gray-200 rounded-lg bg-gray-50">
          <div className="space-y-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Group Name
              </label>
              <input
                type="text"
                value={newGroupName}
                onChange={(e) => setNewGroupName(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Enter group name..."
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Description (optional)
              </label>
              <input
                type="text"
                value={newGroupDescription}
                onChange={(e) => setNewGroupDescription(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Describe this group..."
              />
            </div>
            <div className="flex space-x-2">
              <button
                onClick={handleCreateGroup}
                className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 text-sm"
              >
                Create
              </button>
              <button
                onClick={() => setIsCreating(false)}
                className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 text-sm"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Groups Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {groups.map((group) => (
          <GroupCard
            key={group.id}
            group={group}
            onUpdate={(files) => onGroupUpdate(group.id, files)}
            onDelete={() => onDeleteGroup(group.id)}
          />
        ))}
      </div>

      {groups.length === 0 && !isCreating && (
        <div className="text-center text-gray-500 py-8">
          <p>No groups created yet.</p>
          <p className="text-sm">Create a group to start organizing your files.</p>
        </div>
      )}
    </div>
  );
};

interface GroupCardProps {
  group: GroupItem;
  onUpdate: (files: FileItem[]) => void;
  onDelete: () => void;
}

const GroupCard: React.FC<GroupCardProps> = ({ group, onUpdate, onDelete }) => {
  const [{ isOver }, drop] = useDrop({
    accept: 'file',
    drop: (item: FileItem) => {
      const newFiles = [...group.files, item];
      onUpdate(newFiles);
    },
    collect: (monitor) => ({
      isOver: monitor.isOver(),
    }),
  });

  const removeFile = (fileToRemove: FileItem) => {
    const newFiles = group.files.filter(f => f.path !== fileToRemove.path);
    onUpdate(newFiles);
  };

  const totalSize = group.files.reduce((sum, file) => sum + (file.size || 0), 0);
  const formatSize = (bytes: number) => {
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
  };

  return (
    <div
      ref={drop as any}
      className={`border-2 border-dashed rounded-lg p-4 transition-colors ${
        isOver ? 'border-blue-400 bg-blue-50' : 'border-gray-300'
      }`}
      style={{ borderColor: isOver ? undefined : group.color }}
    >
      <div className="flex justify-between items-start mb-3">
        <div className="flex-1">
          <h4 className="font-medium text-gray-900">{group.name}</h4>
          {group.description && (
            <p className="text-sm text-gray-600 mt-1">{group.description}</p>
          )}
        </div>
        <button
          onClick={onDelete}
          className="text-red-500 hover:text-red-700 text-sm"
          title="Delete group"
        >
          ×
        </button>
      </div>

      <div className="space-y-2">
        <div className="text-xs text-gray-500">
          {group.files.length} files • {formatSize(totalSize)}
        </div>

        {group.files.length === 0 ? (
          <div className="text-center text-gray-400 py-4 text-sm">
            Drop files here to add them to this group
          </div>
        ) : (
          <div className="space-y-1 max-h-32 overflow-y-auto">
            {group.files.map((file, index) => (
              <div
                key={index}
                className="flex items-center justify-between p-2 bg-gray-50 rounded text-sm"
              >
                <span className="truncate flex-1" title={file.name}>
                  {file.name}
                </span>
                <button
                  onClick={() => removeFile(file)}
                  className="text-red-500 hover:text-red-700 ml-2"
                  title="Remove from group"
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default GroupVisualization;