import React from 'react';
import { ArrowRightIcon, CheckCircleIcon } from '@heroicons/react/24/outline';

interface NextStepButtonProps {
  title: string;
  description: string;
  onClick: () => void;
  isCompleted?: boolean;
  disabled?: boolean;
  className?: string;
}

const NextStepButton: React.FC<NextStepButtonProps> = ({
  title,
  description,
  onClick,
  isCompleted = false,
  disabled = false,
  className = ""
}) => {
  const baseClasses = "w-full p-4 border rounded-lg transition-all duration-200 text-left";
  const enabledClasses = isCompleted 
    ? "bg-green-50 border-green-200 hover:bg-green-100" 
    : "bg-blue-50 border-blue-200 hover:bg-blue-100 hover:shadow-md";
  const disabledClasses = "bg-gray-50 border-gray-200 opacity-50 cursor-not-allowed";
  
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`${baseClasses} ${disabled ? disabledClasses : enabledClasses} ${className}`}
    >
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <div className={`font-semibold text-sm ${
            isCompleted 
              ? 'text-green-900' 
              : disabled 
                ? 'text-gray-600' 
                : 'text-blue-900'
          }`}>
            {title}
          </div>
          <div className={`text-xs mt-1 ${
            isCompleted 
              ? 'text-green-700' 
              : disabled 
                ? 'text-gray-500' 
                : 'text-blue-700'
          }`}>
            {description}
          </div>
        </div>
        <div className="flex-shrink-0 ml-3">
          {isCompleted ? (
            <CheckCircleIcon className="w-5 h-5 text-green-600" />
          ) : (
            <ArrowRightIcon className={`w-5 h-5 ${
              disabled ? 'text-gray-400' : 'text-blue-600'
            }`} />
          )}
        </div>
      </div>
    </button>
  );
};

export default NextStepButton;