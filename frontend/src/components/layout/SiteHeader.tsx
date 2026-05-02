'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import React from 'react';

import { SUPPORTED_LANGUAGES, t } from '@/lib/i18n';
import { useLanguage } from '@/context/LanguageContext';
import type { Language } from '@/types';

import ThemeToggle from './ThemeToggle';

type NavItem = {
  href: string;
  labelKey: string;
};

// ═════════════════════════════════════════════════════════════════════════════
// Navigation Items
// ═════════════════════════════════════════════════════════════════════════════
const NAV_ITEMS: NavItem[] = [
  { href: '/', labelKey: 'navHome' },
  { href: '/assistant', labelKey: 'navAssistant' },
  { href: '/about', labelKey: 'navAbout' },
  { href: '/faq', labelKey: 'navFaq' },
  { href: '/how-voting-works', labelKey: 'navHowVoting' },
  { href: '/resources', labelKey: 'navResources' },
];

export default function SiteHeader() {
  const { language, setLanguage } = useLanguage();
  const pathname = usePathname();
  const [open, setOpen] = React.useState(false);

  return (
    <header className="header" role="banner">
      <Link href="/" className="header-logo" aria-label={t('appTitle', language)}>
        <img src="/file.svg" className="header-logo-icon" alt="logo" />
        <span>{t('appTitle', language)}</span>
      </Link>

      <button
        className={`mobile-menu-btn ${open ? 'open' : ''}`}
        aria-expanded={open}
        aria-controls="site-navigation"
        onClick={() => setOpen((s) => !s)}
      >
        <span className="sr-only">Toggle navigation</span>
        <svg
          width="22"
          height="12"
          viewBox="0 0 22 12"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          aria-hidden
        >
          <rect width="22" height="2" rx="1" fill="currentColor" />
          <rect y="5" width="22" height="2" rx="1" fill="currentColor" />
          <rect y="10" width="22" height="2" rx="1" fill="currentColor" />
        </svg>
      </button>

      <nav
        id="site-navigation"
        className={`header-nav ${open ? 'open' : ''}`}
        aria-label={t('navigation', language)}
      >
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`header-link ${active ? 'active' : ''}`}
              aria-current={active ? 'page' : undefined}
              onClick={() => setOpen(false)}
            >
              {t(item.labelKey, language)}
            </Link>
          );
        })}
      </nav>

      <div className="header-actions">
        <ThemeToggle />
        <select
          className="btn btn-ghost btn-sm language-select"
          value={language}
          onChange={(e) => setLanguage(e.target.value as Language)}
          aria-label={t('language', language)}
          id="language-selector"
        >
          {SUPPORTED_LANGUAGES.map((l) => (
            <option key={l.code} value={l.code}>
              {l.nativeLabel}
            </option>
          ))}
        </select>
      </div>
    </header>
  );
}