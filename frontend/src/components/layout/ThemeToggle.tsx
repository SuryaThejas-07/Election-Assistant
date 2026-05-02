'use client';

import { useEffect, useState } from 'react';

const THEMES = ['dark', 'light', 'high-contrast'] as const;
type Theme = (typeof THEMES)[number];

function applyTheme(theme: Theme) {
  try {
    document.documentElement.setAttribute('data-theme', theme);
  } catch {
    /* noop */
  }
}

export default function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>('dark');

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem('theme');
      if (saved === 'light' || saved === 'dark' || saved === 'high-contrast') {
        setTheme(saved);
        return;
      }

      // fallback to system preference after hydration so server and client stay consistent
      const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
      setTheme(prefersLight ? 'light' : 'dark');
    } catch {
      setTheme('dark');
    }
  }, []);

  useEffect(() => {
    applyTheme(theme);
    try {
      window.localStorage.setItem('theme', theme);
    } catch {
      /* noop */
    }
  }, [theme]);

  function nextTheme() {
    const idx = THEMES.indexOf(theme);
    const next = THEMES[(idx + 1) % THEMES.length];
    setTheme(next);
  }

  return (
    <button
      className="btn btn-ghost btn-sm"
      onClick={nextTheme}
      aria-label={`Toggle theme, current ${theme}`}
      title={`Theme: ${theme}. Click to change`}
    >
      {theme === 'dark' && '🌙'}
      {theme === 'light' && '☀️'}
      {theme === 'high-contrast' && '⚡'}
    </button>
  );
}
