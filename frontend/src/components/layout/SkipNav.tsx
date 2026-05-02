'use client';

import { useEffect } from 'react';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';

export default function SkipNav() {
  const { language } = useLanguage();

  useEffect(() => {
    const el = document.getElementById('skip-nav');
    if (!el) return;
    const handler = () => {
      const main = document.getElementById('main-content');
      if (main) main.focus();
    };
    el.addEventListener('click', handler);
    return () => el.removeEventListener('click', handler);
  }, []);

  return (
    <a href="#main-content" className="skip-nav" id="skip-nav">
      {t('skipToMain', language)}
    </a>
  );
}
