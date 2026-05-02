import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { LanguageProvider, useLanguage } from '@/context/LanguageContext';
import type { Language } from '@/types';

// A test component to consume the LanguageContext
const TestComponent = () => {
  const { language, setLanguage } = useLanguage();

  return (
    <div>
      <span data-testid="current-lang">{language}</span>
      <button onClick={() => setLanguage('hi' as Language)}>Set Hindi</button>
      <button onClick={() => setLanguage('en' as Language)}>Set English</button>
    </div>
  );
};

describe('LanguageContext', () => {
  it('provides default English language', () => {
    render(
      <LanguageProvider>
        <TestComponent />
      </LanguageProvider>
    );

    expect(screen.getByTestId('current-lang')).toHaveTextContent('en');
  });

  it('updates language when setLanguage is called', () => {
    render(
      <LanguageProvider>
        <TestComponent />
      </LanguageProvider>
    );

    // Initial state
    expect(screen.getByTestId('current-lang')).toHaveTextContent('en');

    // Switch to Hindi
    fireEvent.click(screen.getByText('Set Hindi'));
    expect(screen.getByTestId('current-lang')).toHaveTextContent('hi');

    // Switch back to English
    fireEvent.click(screen.getByText('Set English'));
    expect(screen.getByTestId('current-lang')).toHaveTextContent('en');
  });
});
