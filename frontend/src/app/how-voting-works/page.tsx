'use client';

import Link from 'next/link';
import SiteHeader from '@/components/layout/SiteHeader';
import Footer from '@/components/layout/Footer';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';
import styles from '../public-page.module.css';

const STEPS = [
  { icon: '✅', titleKey: 'step1Title', descKey: 'step1Desc' },
  { icon: '📝', titleKey: 'step2Title', descKey: 'step2Desc' },
  { icon: '📋', titleKey: 'step3Title', descKey: 'step3Desc' },
  { icon: '🗳️', titleKey: 'step4Title', descKey: 'step4Desc' },
];

export default function HowVotingWorksPage() {
  const { language } = useLanguage();

  return (
    <>
      <SiteHeader />
      <main id="main-content" role="main" className={styles.pageShell}>
        <section className={`card ${styles.heroCard}`} aria-labelledby="hvw-title">
          <div className={styles.heroCopy}>
            <span className="hero-badge" aria-hidden="true">🗳️ {t('navHowVoting', language)}</span>
            <h1 id="hvw-title">{t('navHowVoting', language)}</h1>
            <p className={styles.heroIntro}>{t('homeHighlightsIntro', language)}</p>
            <div className={styles.heroActions}>
              <Link href="/assistant" className="btn btn-primary btn-lg">{t('checkEligibility', language)}</Link>
              <Link href="/resources" className="btn btn-secondary btn-lg">{t('navResources', language)}</Link>
            </div>
          </div>

          <aside className={styles.heroStack} aria-hidden="true">
            <div className={styles.panelCard}>
              <p className={styles.panelTitle}>{t('homeOverviewTitle', language)}</p>
              <ul className={styles.panelList}>
                <li>{t('homeOverviewItem1', language)}</li>
                <li>{t('homeOverviewItem2', language)}</li>
                <li>{t('homeOverviewItem3', language)}</li>
              </ul>
            </div>
          </aside>
        </section>

        {/* Steps Grid */}
        <section className={styles.featuresSection} aria-labelledby="hvw-steps-title">
            <div className={styles.featuresInner}>
            <h2 id="hvw-steps-title">{t('homeJourneyTitle', language)}</h2>
            <p className={styles.featuresSub}>{t('homeJourneyStep1Desc', language)}</p>

            <div className={styles.featureGrid}>
              {STEPS.map((step, idx) => {
                const titleKey = `homeJourneyStep${idx + 1}Title` as const;
                const descKey = `homeJourneyStep${idx + 1}Desc` as const;
                return (
                  <article key={titleKey} className={`card ${styles.featureCard}`}>
                    <div className={styles.featureIcon} aria-hidden="true">{step.icon}</div>
                    <h3>{t(titleKey, language)}</h3>
                    <p className={styles.cardBody}>{t(descKey, language)}</p>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        <Footer />
      </main>
    </>
  );
}
