'use client';

import { useState, useCallback } from 'react';
import { api } from '@/lib/api';
import type {
  SessionResponse,
  AssessResponse,
  ChatMessage,
  FSMState,
  VoterStatus,
  Language,
} from '@/types';

interface AssistantState {
  sessionId: string | null;
  currentState: FSMState;
  assessResponse: AssessResponse | null;
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  eli10Mode: boolean;
}

/**
 * Main state management hook for the Election Assistant.
 * Manages session lifecycle, FSM state, chat messages, and API calls.
 */
export function useElectionAssistant(language: Language = 'en') {
  const [state, setState] = useState<AssistantState>({
    sessionId: null,
    currentState: 'WELCOME',
    assessResponse: null,
    messages: [],
    isLoading: false,
    error: null,
    eli10Mode: false,
  });

  const startSession = useCallback(async () => {
    setState((s) => ({ ...s, isLoading: true, error: null }));
    try {
      const res: SessionResponse = await api.createSession(language);
      setState((s) => ({
        ...s,
        sessionId: res.session_id,
        currentState: res.current_state,
        isLoading: false,
        messages: [
          {
            id: 'welcome',
            role: 'assistant',
            content: res.message,
            timestamp: new Date(),
          },
        ],
      }));
      return res;
    } catch (err) {
      setState((s) => ({
        ...s,
        isLoading: false,
        error: err instanceof Error ? err.message : 'Failed to start session',
      }));
      return null;
    }
  }, [language]);

  const assess = useCallback(
    async (age: number, userState: string, city: string, voterStatus: VoterStatus) => {
      if (!state.sessionId) return null;
      setState((s) => ({ ...s, isLoading: true, error: null }));
      try {
        const res = await api.assess({
          session_id: state.sessionId,
          age,
          state: userState,
          city,
          voter_status: voterStatus,
        });
        setState((s) => ({
          ...s,
          currentState: res.current_state,
          assessResponse: res,
          isLoading: false,
        }));
        return res;
      } catch (err) {
        setState((s) => ({
          ...s,
          isLoading: false,
          error: err instanceof Error ? err.message : 'Assessment failed',
        }));
        return null;
      }
    },
    [state.sessionId]
  );

  const sendMessage = useCallback(
    async (message: string) => {
      if (!state.sessionId || !message.trim()) return null;
      const userMsg: ChatMessage = {
        id: `user-${Date.now()}`,
        role: 'user',
        content: message.trim(),
        timestamp: new Date(),
      };
      setState((s) => ({
        ...s,
        messages: [...s.messages, userMsg],
        isLoading: true,
        error: null,
      }));

      try {
        const res = await api.chat({
          session_id: state.sessionId,
          message: message.trim(),
          language,
          eli10_mode: state.eli10Mode,
        });
        const assistantMsg: ChatMessage = {
          id: `assistant-${Date.now()}`,
          role: 'assistant',
          content: res.response,
          timestamp: new Date(),
          source: res.source,
        };
        setState((s) => ({
          ...s,
          messages: [...s.messages, assistantMsg],
          isLoading: false,
        }));
        return res;
      } catch (err) {
        setState((s) => ({
          ...s,
          isLoading: false,
          error: err instanceof Error ? err.message : 'Chat failed',
        }));
        return null;
      }
    },
    [state.sessionId, state.eli10Mode, language]
  );

  const toggleEli10 = useCallback(() => {
    setState((s) => ({ ...s, eli10Mode: !s.eli10Mode }));
  }, []);

  const resetSession = useCallback(() => {
    setState({
      sessionId: null,
      currentState: 'WELCOME',
      assessResponse: null,
      messages: [],
      isLoading: false,
      error: null,
      eli10Mode: false,
    });
  }, []);

  return {
    ...state,
    startSession,
    assess,
    sendMessage,
    toggleEli10,
    resetSession,
  };
}
