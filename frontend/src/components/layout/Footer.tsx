'use client';

import { useEffect, useState } from 'react';
import styles from '@/app/public-page.module.css';
import { api } from '@/lib/api';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';

export default function Footer() {
  const [status, setStatus] = useState<{ services?: Record<string, string>; status?: string }>({});

  useEffect(() => {
    let mounted = true;
    api
      .health()
      .then((h) => {
        if (mounted) setStatus(h);
      })
      .catch(() => {
        if (mounted) setStatus({ status: 'degraded' });
      });
    return () => {
      mounted = false;
    };
  }, []);

  const geminiStatus = status.services?.gemini === 'ok' ? 'online' : 'offline';
  const { language } = useLanguage();

  return (
    <footer className="footer" role="contentinfo">
      <div className={styles.footerInner}>
        <p>{t('footer', language)}</p>
        <p className="result-meta">{`${t('poweredBy', language)} — ${geminiStatus}`}</p>
      </div>
    </footer>
  );
}
