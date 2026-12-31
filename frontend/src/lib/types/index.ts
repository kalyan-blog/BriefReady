export type User = { name: string; email: string; show_evidence: boolean; is_demo: boolean };
export type Status = 'CONFIRMED' | 'UNCLEAR' | 'MISSING';
export const statuses: Status[] = ['CONFIRMED', 'UNCLEAR', 'MISSING'];
export const sections = {
  objective: 'Objective',
  scope: 'Scope',
  confirmed_deliverables: 'Confirmed deliverables',
  functional_requirements: 'Functional requirements',
  non_functional_requirements: 'Non-functional requirements',
  constraints: 'Constraints',
  timeline: 'Timeline',
  budget: 'Budget',
  responsibilities: 'Responsibilities',
  acceptance_criteria: 'Acceptance criteria'
};
export type Section = keyof typeof sections;
export type Content = Record<Section, string>;
export const sectionKeys = Object.keys(sections) as Section[];
export type Evidence = {
  category: string;
  kind: string;
  requirement_text: string;
  source_quote: string | null;
  evidence_start: number | null;
  reason: string;
  clarification_question: string | null;
};
export type Assessed = Evidence & { status: Status; priority: number };
export type Requirement = Evidence & {
  id: string;
  ai_text: string;
  ai_status: Status;
  effective_status: Status;
  user_status_override: Status | null;
  user_modified: boolean;
  checked: boolean;
};
export type Preview = {
  original_request: string;
  title: string;
  model_name: string;
  requirements: Assessed[];
  brief: Content;
  readiness_score: number;
  critical: string[];
};
export type Approval = { analysis_id: string; preview: Preview; reused?: boolean };
export type Summary = {
  id: string;
  title: string;
  updated_at: string;
  created_at: string;
  readiness_score: number;
  runs: number;
};
export type Question = { id: string; priority: number; question: string; is_answered: boolean };
export type Project = {
  id: string;
  title: string;
  revision: number;
  updated_at: string;
  original_request: string;
  requirements: Requirement[];
  critical: string[];
  questions: Question[];
  brief: { brief_content: Content; edited_fields: string[]; readiness_score: number };
  history: { run_number: number; created_at: string; model_name: string }[];
};
export type Run = { analysis_result: Preview; workspace_snapshot: Project | null };
export type Usage = { attempts: number; failures: number; limit: number };
