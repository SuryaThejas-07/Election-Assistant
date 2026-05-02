'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import SiteHeader from '@/components/layout/SiteHeader';
import { useLanguage } from '@/context/LanguageContext';
import { useElectionAssistant } from '@/hooks/useElectionAssistant';
import { t } from '@/lib/i18n';
import { api } from '@/lib/api';
import type { VoterStatus, TimelineEvent } from '@/types';

const INDIAN_STATES = [
  'Andhra Pradesh',
  'Arunachal Pradesh',
  'Assam',
  'Bihar',
  'Chhattisgarh',
  'Delhi',
  'Goa',
  'Gujarat',
  'Haryana',
  'Himachal Pradesh',
  'Jharkhand',
  'Karnataka',
  'Kerala',
  'Madhya Pradesh',
  'Maharashtra',
  'Manipur',
  'Meghalaya',
  'Mizoram',
  'Nagaland',
  'Odisha',
  'Punjab',
  'Rajasthan',
  'Sikkim',
  'Tamil Nadu',
  'Telangana',
  'Tripura',
  'Uttar Pradesh',
  'Uttarakhand',
  'West Bengal',
  'Jammu and Kashmir',
  'Ladakh',
  'Chandigarh',
  'Puducherry',
];

export default function AssistantPage() {
  const { language } = useLanguage();
  const assistant = useElectionAssistant(language);
  const [highContrast, setHighContrast] = useState(false);

  // Form state
  const [age, setAge] = useState('');
  const [userState, setUserState] = useState('');
  const [city, setCity] = useState('');
  const [voterStatus, setVoterStatus] = useState<VoterStatus>('unknown');

  // Chat state
  const [chatInput, setChatInput] = useState('');
  const [showChat, setShowChat] = useState(false);
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatInputRef = useRef<HTMLInputElement>(null);

  // Debounce timer ref for chat
  const debounceRef = useRef<NodeJS.Timeout | null>(null);

  // Start session on mount
  useEffect(() => {
    assistant.startSession();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Scroll chat to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [assistant.messages]);

  // Toggle high contrast
  useEffect(() => {
    document.body.classList.toggle('high-contrast', highContrast);
  }, [highContrast]);

  const handleAssess = async (e: React.FormEvent) => {
    e.preventDefault();
    const ageNum = parseInt(age, 10);
    if (isNaN(ageNum) || ageNum < 1 || ageNum > 150) return;
    if (!userState) return;

    await assistant.assess(ageNum, userState, city, voterStatus);

    // Load timeline for selected state
    try {
      const tl = await api.getTimeline(userState);
      setTimeline(tl.events);
    } catch {
      setTimeline([]);
    }
  };

  const handleSendMessage = useCallback(async () => {
    const msg = chatInput.trim();
    if (!msg) return;
    setChatInput('');

    // Debounce: clear any pending send
    if (debounceRef.current) clearTimeout(debounceRef.current);

    debounceRef.current = setTimeout(async () => {
      await assistant.sendMessage(msg);
      chatInputRef.current?.focus();
    }, 300);
  }, [chatInput, assistant]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleSuggestionClick = (suggestion: string) => {
    setChatInput(suggestion);
    setTimeout(() => {
      assistant.sendMessage(suggestion);
    }, 100);
  };

  const { assessResponse, messages, isLoading, error, eli10Mode } = assistant;

  return (
    <div className={highContrast ? 'high-contrast' : ''}>
      <SiteHeader />

      <div className="assistant-toolbar">
        <button
          className={`toggle ${eli10Mode ? 'active' : ''}`}
          onClick={assistant.toggleEli10}
          aria-pressed={eli10Mode}
          aria-label={t('eli10Tooltip', language)}
          title={t('eli10Tooltip', language)}
          id="eli10-toggle"
        >
          <span className="toggle-switch" aria-hidden="true" />
          <span>🧒 {t('eli10Mode', language)}</span>
        </button>
        <button
          className={`toggle ${highContrast ? 'active' : ''}`}
          onClick={() => setHighContrast(!highContrast)}
          aria-pressed={highContrast}
          aria-label={t('highContrast', language)}
          id="contrast-toggle"
        >
          <span className="toggle-switch" aria-hidden="true" />
          <span>🔲 {t('highContrast', language)}</span>
        </button>
        <button className="btn btn-ghost btn-sm" onClick={assistant.resetSession} id="reset-btn">
          🔄 {t('startOver', language)}
        </button>
      </div>

      <main id="main-content" role="main" className="assistant-layout">
        {/* Left Panel — Guided Flow */}
        <div>
          {/* Progress Bar */}
          {assessResponse && (
            <div style={{ marginBottom: 'var(--space-lg)' }}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  marginBottom: 'var(--space-xs)',
                }}
              >
                <span style={{ fontSize: '0.85rem', color: 'var(--color-text-secondary)' }}>
                  {t('progress', language)}
                </span>
                <span style={{ fontSize: '0.85rem', color: 'var(--color-primary-light)' }}>
                  {t('step', language)} {assessResponse.progress.current} {t('of', language)}{' '}
                  {assessResponse.progress.total}
                </span>
              </div>
              <div
                className="progress-bar"
                role="progressbar"
                aria-valuenow={assessResponse.progress.percentage}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label={`${t('progress', language)}: ${assessResponse.progress.percentage}%`}
              >
                <div
                  className="progress-bar-fill"
                  style={{ width: `${assessResponse.progress.percentage}%` }}
                />
              </div>
            </div>
          )}

          {/* Eligibility Form (shown when no assessment yet) */}
          {!assessResponse && (
            <form
              className="eligibility-form card"
              onSubmit={handleAssess}
              aria-label="Eligibility check form"
            >
              <h2>{t('checkEligibility', language)}</h2>
              <p className="muted-text center-text">{t('personalizedGuideIntro', language)}</p>

              <div className="input-group">
                <label htmlFor="age-input">{t('age', language)} *</label>
                <input
                  id="age-input"
                  className="input-field"
                  type="number"
                  min="1"
                  max="150"
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                  required
                  aria-required="true"
                  placeholder={t('enterAgePlaceholder', language)}
                />
              </div>

              <div className="input-group">
                <label htmlFor="state-select">{t('state', language)} *</label>
                <select
                  id="state-select"
                  className="input-field"
                  value={userState}
                  onChange={(e) => setUserState(e.target.value)}
                  required
                  aria-required="true"
                >
                  <option value="">{t('selectStatePlaceholder', language)}</option>
                  {INDIAN_STATES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>

              <div className="input-group">
                <label htmlFor="city-input">{t('city', language)}</label>
                <input
                  id="city-input"
                  className="input-field"
                  type="text"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  placeholder={t('enterCityPlaceholder', language)}
                />
              </div>

              <div className="input-group">
                <label htmlFor="voter-status">{t('voterStatus', language)}</label>
                <select
                  id="voter-status"
                  className="input-field"
                  value={voterStatus}
                  onChange={(e) => setVoterStatus(e.target.value as VoterStatus)}
                >
                  <option value="unknown">{t('unknown', language)}</option>
                  <option value="registered">{t('registered', language)}</option>
                  <option value="not_registered">{t('notRegistered', language)}</option>
                </select>
              </div>

              <button
                type="submit"
                className="btn btn-primary btn-lg"
                disabled={isLoading}
                id="assess-btn"
              >
                {isLoading ? '...' : t('submit', language)}
              </button>
            </form>
          )}

          {/* Error */}
          {error && (
            <div className="error-message" role="alert" aria-live="assertive">
              ⚠️ {error}
            </div>
          )}

          {/* Assessment Results */}
          {assessResponse && (
            <div className="guided-flow">
              {/* Countdown for underage */}
              {assessResponse.countdown_days !== null && (
                <div className="countdown" role="status" aria-label="Eligibility countdown">
                  <div className="countdown-number">{assessResponse.countdown_days}</div>
                  <p className="muted-text result-meta">
                    {t('daysUntilEligible', language)}
                  </p>
                </div>
              )}

              {/* Guidance */}
              <div className="card">
                <h2 style={{ marginBottom: 'var(--space-lg)' }}>{assessResponse.guidance.title}</h2>

                {assessResponse.guidance.steps.map((step) => (
                  <div key={step.step_number} className="step-card">
                    <div className="step-number" aria-hidden="true">
                      {step.step_number}
                    </div>
                    <div className="step-content">
                      <h4>{step.title}</h4>
                      <p>{step.description}</p>
                    </div>
                  </div>
                ))}

                {/* Documents */}
                {assessResponse.guidance.documents_needed.length > 0 && (
                  <div style={{ marginTop: 'var(--space-lg)' }}>
                    <h4
                      style={{
                        marginBottom: 'var(--space-sm)',
                        color: 'var(--color-text-secondary)',
                      }}
                    >
                      📄 {t('documentsNeeded', language)}
                    </h4>
                    <div className="documents-list">
                      {assessResponse.guidance.documents_needed.map((doc) => (
                        <span key={doc} className="doc-tag">
                          {doc}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Estimated Time */}
                {assessResponse.guidance.estimated_time && (
                  <p className="muted-text result-meta">
                    ⏱️ {t('estimatedTime', language)}: {assessResponse.guidance.estimated_time}
                  </p>
                )}

                {/* Links */}
                {assessResponse.guidance.helpful_links.length > 0 && (
                  <div className="result-links">
                    <h4
                      style={{
                        marginBottom: 'var(--space-sm)',
                        color: 'var(--color-text-secondary)',
                      }}
                    >
                      🔗 {t('helpfulLinks', language)}
                    </h4>
                    {assessResponse.guidance.helpful_links.map((link) => (
                      <a
                        key={link.url}
                        href={link.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="helpful-link"
                      >
                        {link.label} ↗
                      </a>
                    ))}
                  </div>
                )}
              </div>

              {/* Quick Actions */}
              <div className="actions-row">
                {assessResponse.next_actions.map((action) => (
                  <button
                    key={action.action_id}
                    className="btn btn-secondary btn-sm"
                    onClick={() => {
                      if (action.action_id === 'chat') setShowChat(true);
                    }}
                  >
                    {action.label}
                  </button>
                ))}
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => setShowChat(!showChat)}
                  id="toggle-chat-btn"
                >
                  💬 {showChat ? t('guidedMode', language) : t('chatMode', language)}
                </button>
              </div>

              {/* Timeline */}
              {timeline.length > 0 && (
                <div className="card">
                  <h3 style={{ marginBottom: 'var(--space-lg)' }}>
                    📅 {t('timeline', language)} — {userState}
                  </h3>
                  <div className="timeline" role="list" aria-label="Election timeline">
                    {timeline.map((event, i) => (
                      <div key={i} className="timeline-item" role="listitem">
                        <div className={`timeline-dot ${event.status}`} aria-hidden="true" />
                        <div className="timeline-date">{event.date}</div>
                        <div className="timeline-event">{event.event}</div>
                        <div className="timeline-desc">{event.description}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Right Panel — Chat */}
        <div className="chat-window" role="complementary" aria-label="AI Chat Assistant">
          <div className="chat-header">
            <h3>💬 {t('chatMode', language)}</h3>
            {eli10Mode && <span className="hero-badge">🧒 ELI10</span>}
          </div>

          <div className="chat-messages" role="log" aria-live="polite" aria-label="Chat messages">
            {messages.map((msg) => (
              <div key={msg.id} className={`chat-bubble ${msg.role}`}>
                <div className="chat-content">{msg.content}</div>
                {msg.source && (
                  <div className="chat-source" aria-label={`Source: ${msg.source}`}>
                    {msg.source === 'cache'
                      ? `⚡ ${t('sourceCache', language)}`
                      : msg.source === 'gemini'
                        ? `🤖 ${t('sourceGemini', language)}`
                        : `📚 ${t('sourceBuiltin', language)}`}
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="chat-bubble assistant" aria-label="Loading response">
                <div className="loading-dots">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Suggestions */}
          <div className="suggestions">
            {(assessResponse
              ? [
                  t('suggestionDocuments', language),
                  t('suggestionVotingHow', language),
                  t('suggestionPollingStation', language),
                ]
              : [
                  t('checkEligibility', language),
                  t('registerToVote', language),
                  t('votingDayInfo', language),
                ]
            ).map((s) => (
              <button key={s} className="suggestion-chip" onClick={() => handleSuggestionClick(s)}>
                {s}
              </button>
            ))}
          </div>

          <div className="chat-input-area">
            <input
              ref={chatInputRef}
              className="input-field"
              type="text"
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={t('typeMessage', language)}
              disabled={isLoading}
              aria-label={t('typeMessage', language)}
              id="chat-input"
            />
            <button
              className="btn btn-primary"
              onClick={handleSendMessage}
              disabled={isLoading || !chatInput.trim()}
              aria-label={t('sendMessage', language)}
              id="send-btn"
            >
              {t('sendMessage', language)}
            </button>
          </div>
        </div>
      </main>

      <footer className="footer" role="contentinfo">
        <p>{t('poweredBy', language)}</p>
      </footer>
    </div>
  );
}
