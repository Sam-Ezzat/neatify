import React from 'react';
import { 
  FolderIcon, 
  MagnifyingGlassIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  ArrowRightIcon,
  EyeIcon
} from '@heroicons/react/24/outline';

interface WorkflowStep {
  id: string;
  title: string;
  description: string;
  icon: React.ComponentType<any>;
  route: string;
  isCompleted: boolean;
  isActive: boolean;
}

interface WorkflowGuideProps {
  currentStep: string;
  onNavigate: (route: string) => void;
  completedSteps: string[];
  className?: string;
}

const WorkflowGuide: React.FC<WorkflowGuideProps> = ({ 
  currentStep, 
  onNavigate, 
  completedSteps,
  className = ""
}) => {
  const steps: WorkflowStep[] = [
    {
      id: 'scan',
      title: 'Scan Folder',
      description: 'Choose a folder to organize',
      icon: MagnifyingGlassIcon,
      route: '/scan',
      isCompleted: completedSteps.includes('scan'),
      isActive: currentStep === 'scan'
    },
    {
      id: 'files',
      title: 'Browse Files',
      description: 'Explore and select files',
      icon: FolderIcon,
      route: '/files',
      isCompleted: completedSteps.includes('files'),
      isActive: currentStep === 'files'
    },
    {
      id: 'organize',
      title: 'Auto-Organize',
      description: 'Let AI create groups',
      icon: DocumentTextIcon,
      route: '/organize',
      isCompleted: completedSteps.includes('organize'),
      isActive: currentStep === 'organize'
    },
    {
      id: 'review',
      title: 'Review Groups',
      description: 'Check AI suggestions',
      icon: EyeIcon,
      route: '/groups',
      isCompleted: completedSteps.includes('review'),
      isActive: currentStep === 'review'
    },
    {
      id: 'complete',
      title: 'Apply Changes',
      description: 'Finalize organization',
      icon: CheckCircleIcon,
      route: '/complete',
      isCompleted: completedSteps.includes('complete'),
      isActive: currentStep === 'complete'
    }
  ];

  const getStepStatus = (step: WorkflowStep) => {
    if (step.isCompleted) return 'completed';
    if (step.isActive) return 'active';
    return 'pending';
  };

  const getStepStyles = (status: string) => {
    switch (status) {
      case 'completed':
        return {
          container: 'bg-green-50 border-green-200 hover:bg-green-100',
          icon: 'text-green-600 bg-green-100',
          title: 'text-green-900',
          description: 'text-green-700'
        };
      case 'active':
        return {
          container: 'bg-blue-50 border-blue-300 hover:bg-blue-100 ring-2 ring-blue-200',
          icon: 'text-blue-600 bg-blue-100',
          title: 'text-blue-900 font-semibold',
          description: 'text-blue-700'
        };
      default:
        return {
          container: 'bg-gray-50 border-gray-200 hover:bg-gray-100',
          icon: 'text-gray-500 bg-gray-100',
          title: 'text-gray-700',
          description: 'text-gray-500'
        };
    }
  };

  return (
    <div className={`bg-white rounded-lg border border-gray-200 p-4 ${className}`}>
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        File Organization Workflow
      </h3>
      
      <div className="space-y-3">
        {steps.map((step, index) => {
          const status = getStepStatus(step);
          const styles = getStepStyles(status);
          const IconComponent = step.icon;
          
          return (
            <div key={step.id} className="relative">
              <button
                onClick={() => onNavigate(step.route)}
                className={`w-full flex items-center p-3 rounded-lg border transition-all duration-200 ${styles.container}`}
                disabled={status === 'pending' && !completedSteps.includes(steps[index - 1]?.id)}
              >
                <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${styles.icon}`}>
                  {step.isCompleted ? (
                    <CheckCircleIcon className="w-6 h-6" />
                  ) : (
                    <IconComponent className="w-6 h-6" />
                  )}
                </div>
                
                <div className="flex-1 ml-3 text-left">
                  <div className={`text-sm font-medium ${styles.title}`}>
                    {step.title}
                  </div>
                  <div className={`text-xs ${styles.description}`}>
                    {step.description}
                  </div>
                </div>
                
                {status === 'active' && (
                  <ArrowRightIcon className="w-5 h-5 text-blue-600" />
                )}
                
                {step.isCompleted && (
                  <CheckCircleIcon className="w-5 h-5 text-green-600" />
                )}
              </button>
              
              {/* Connection line */}
              {index < steps.length - 1 && (
                <div className="absolute left-8 top-full w-0.5 h-3 bg-gray-200"></div>
              )}
            </div>
          );
        })}
      </div>
      
      <div className="mt-4 p-3 bg-blue-50 rounded-lg">
        <div className="text-sm text-blue-800">
          <strong>Next Step:</strong> {
            steps.find(s => !s.isCompleted)?.description || 'All steps completed!'
          }
        </div>
      </div>
    </div>
  );
};

export default WorkflowGuide;