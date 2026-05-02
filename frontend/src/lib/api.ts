/**
 * API client with error handling and debounce support.
 * All API calls go through /api/* which Nginx proxies to FastAPI.
 */

import type {
  AssessResponse,
  ChatResponse,
  SessionResponse,
  TimelineResponse,
  VoterStatus,
  Language,
} from '@/types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || '/api';

class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });

  if (!res.ok) {
    const errorBody = await res.json().catch(() => ({}));
    throw new ApiError(res.status, errorBody.detail || errorBody.error || 'Request failed');
  }

  return res.json();
}

export const api = {
  createSession(language: Language = 'en'): Promise<SessionResponse> {
    return request('/session', {
      method: 'POST',
      body: JSON.stringify({ language }),
    });
  },

  assess(params: {
    session_id: string;
    age: number;
    state: string;
    city?: string;
    voter_status: VoterStatus;
  }): Promise<AssessResponse> {
    return request('/assess', {
      method: 'POST',
      body: JSON.stringify(params),
    });
  },

  chat(params: {
    session_id: string;
    message: string;
    language?: Language;
    eli10_mode?: boolean;
  }): Promise<ChatResponse> {
    return request('/chat', {
      method: 'POST',
      body: JSON.stringify(params),
    });
  },

  getTimeline(state: string = 'default'): Promise<TimelineResponse> {
    return request(`/timeline?state=${encodeURIComponent(state)}`);
  },

  // Health check for backend services (firestore, gemini)
  health(): Promise<{ status: string; services: Record<string, string> }> {
    return request('/health');
  },
};
