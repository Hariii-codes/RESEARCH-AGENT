export interface NodeEvent {
  node: string;
  status: 'running' | 'done' | 'error';
  message?: string;
  sub_questions?: string[];
  synthesis?: string;
}

export interface Contradiction {
  claim_a: string;
  source_a: string;
  claim_b: string;
  source_b: string;
  confidence: number;
}

export interface ReportSection {
  heading: string;
  content: string;
  confidence: number;
  citations: string[];
}

export interface CompleteEvent {
  type: 'complete';
  report: ReportSection[];
  confidence: number;
  contradictions: Contradiction[];
  synthesis: string;
}

export interface ResearchNode {
  id: string;
  type: string;
  data: {
    label: string;
    status: 'idle' | 'running' | 'done' | 'error';
    message?: string;
  };
  position: { x: number; y: number };
}

export interface ResearchEdge {
  id: string;
  source: string;
  target: string;
  type?: string;
  animated?: boolean;
  style?: React.CSSProperties;
  label?: string;
}
