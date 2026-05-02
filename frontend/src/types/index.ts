/**
 * TypeScript type definitions mirroring backend API schemas.
 * Kept in sync with backend/app/models/schemas.py
 */

export type VoterStatus = 'registered' | 'not_registered' | 'unknown';
export type Language = 'en' | 'hi' | 'te' | 'ta' | 'kn';
export type FSMState =
  | 'WELCOME'
  | 'ELIGIBILITY_CHECK'
  | 'UNDERAGE_GUIDANCE'
  | 'REGISTRATION_GUIDE'
  | 'VOTING_DAY_READY'
  | 'ELI10_MODE'
  | 'CHAT_MODE';

export interface QuickAction {
  label: string;
  action_id: string;
}

export interface SessionResponse {
  session_id: string;
  current_state: FSMState;
  message: string;
  quick_actions: QuickAction[];
}

export interface GuidanceStep {
  step_number: number;
  title: string;
  description: string;
  is_completed: boolean;
}

export interface GuidanceResponse {
  title: string;
  steps: GuidanceStep[];
  documents_needed: string[];
  estimated_time: string;
  helpful_links: Array<{ label: string; url: string }>;
}

export interface ProgressInfo {
  current: number;
  total: number;
  percentage: number;
}

export interface AssessResponse {
  session_id: string;
  current_state: FSMState;
  guidance: GuidanceResponse;
  progress: ProgressInfo;
  next_actions: QuickAction[];
  countdown_days: number | null;
}

export interface ChatResponse {
  response: string;
  source: 'cache' | 'gemini' | 'static';
  suggestions: string[];
  current_state: FSMState;
}

export interface TimelineEvent {
  date: string;
  event: string;
  description: string;
  status: 'completed' | 'upcoming' | 'in_progress';
}

export interface TimelineResponse {
  state: string;
  events: TimelineEvent[];
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  source?: string;
}

export interface UserContext {
  age: number;
  state: string;
  city: string;
  voterStatus: VoterStatus;
}
