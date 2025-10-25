// Workflow utilities for tracking user progress through the app

export interface WorkflowStep {
  id: string;
  title: string;
  description: string;
  route: string;
  dependencies: string[]; // Steps that must be completed before this one
}

export const WORKFLOW_STEPS: WorkflowStep[] = [
  {
    id: 'scan',
    title: 'Scan Folder',
    description: 'Choose a folder to organize',
    route: '/',
    dependencies: []
  },
  {
    id: 'files',
    title: 'Browse Files',
    description: 'Explore and select files',
    route: '/files',
    dependencies: ['scan']
  },
  {
    id: 'organize',
    title: 'Create Groups',
    description: 'Let AI organize files into groups',
    route: '/files', // Same as files page for now
    dependencies: ['files']
  },
  {
    id: 'review',
    title: 'Review Groups',
    description: 'Check AI suggestions',
    route: '/analysis',
    dependencies: ['organize']
  },
  {
    id: 'complete',
    title: 'Apply Changes',
    description: 'Finalize file organization',
    route: '/analysis',
    dependencies: ['review']
  }
];

export class WorkflowManager {
  private static STORAGE_KEY = 'neatify_completed_steps';

  static getCompletedSteps(): string[] {
    try {
      const saved = localStorage.getItem(this.STORAGE_KEY);
      return saved ? JSON.parse(saved) : [];
    } catch {
      return [];
    }
  }

  static markStepCompleted(stepId: string): void {
    const completed = this.getCompletedSteps();
    if (!completed.includes(stepId)) {
      completed.push(stepId);
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(completed));
    }
  }

  static isStepCompleted(stepId: string): boolean {
    return this.getCompletedSteps().includes(stepId);
  }

  static canAccessStep(stepId: string): boolean {
    const step = WORKFLOW_STEPS.find(s => s.id === stepId);
    if (!step) return false;
    
    return step.dependencies.every(dep => this.isStepCompleted(dep));
  }

  static getCurrentStep(): string {
    const completed = this.getCompletedSteps();
    const nextStep = WORKFLOW_STEPS.find(step => 
      !completed.includes(step.id) && this.canAccessStep(step.id)
    );
    return nextStep?.id || 'scan';
  }

  static getNextSteps(currentStep: string): WorkflowStep[] {
    const currentIndex = WORKFLOW_STEPS.findIndex(s => s.id === currentStep);
    if (currentIndex === -1) return [];
    
    return WORKFLOW_STEPS.slice(currentIndex + 1, currentIndex + 4)
      .filter(step => this.canAccessStep(step.id));
  }

  static resetProgress(): void {
    localStorage.removeItem(this.STORAGE_KEY);
  }
}

export default WorkflowManager;