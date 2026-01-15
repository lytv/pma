export interface Feature {
  id: string;
  title: string;
  description: string;
  category: string;
  status: 'backlog' | 'in_progress' | 'completed';
  priority: number;
  complexity: 'simple' | 'moderate' | 'complex';
  prioritizationScore?: number;
  riceScore?: {
    reach: number;
    impact: number;
    confidence: number;
    effort: number;
    score: number;
  };
  createdAt: string;
  updatedAt: string;
}

export type SortField = 'title' | 'category' | 'priority' | 'score' | 'complexity' | 'status' | 'createdAt';
export type SortDirection = 'asc' | 'desc';

export interface SortConfig {
  field: SortField;
  direction: SortDirection;
}

export interface FilterConfig {
  search: string;
  category: string;
  status: string;
  complexity: string;
  priorityMin: number;
  priorityMax: number;
}
