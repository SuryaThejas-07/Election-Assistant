'use client';

import Link from 'next/link';
import SiteHeader from '@/components/layout/SiteHeader';
import Footer from '@/components/layout/Footer';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';
import styles from '../public-page.module.css';

const FAQ_ITEMS = [
  { questionKey: 'faqQuestion1', answerKey: 'faqAnswer1' },
  { questionKey: 'faqQuestion2', answerKey: 'faqAnswer2' },
  { questionKey: 'faqQuestion3', answerKey: 'faqAnswer3' },
];

const FAQ_CARDS = [
  { icon: '❓', titleKey: 'askQuestion', descKey: 'faqFastAnswersBody' },
  { icon: '✅', titleKey: 'checkEligibility', descKey: 'homeCtaBody' },
  { icon: '🆔', title: 'Documents Required', descKey: 'suggestionDocuments' },
  { icon: '🗳️', titleKey: 'votingDayInfo', descKey: 'homeMetric3' },
];

export default function FaqPage() {
  const { language } = useLanguage();

  return (
    <>
      <SiteHeader />
      <main id="main-content" role="main" className={styles.pageShell}>
        <section className={`card ${styles.heroCard}`} aria-labelledby="faq-title">
          <div className={styles.heroCopy}>
            <span className="hero-badge" aria-hidden="true">❓ {t('helpCenter', language) || 'Help Center'}</span>
            <h1 id="faq-title">{t('faqTitle', language)}</h1>
            <p className={styles.heroIntro}>{t('faqIntro', language)}</p>
            <div className={styles.heroActions}>
              <Link href="/assistant" className="btn btn-primary btn-lg">{t('getStarted', language)}</Link>
              <Link href="/resources" className="btn btn-secondary btn-lg">{t('navResources', language)}</Link>
            </div>
          </div>

          <aside className={styles.heroStack} aria-hidden="true">
            <div className={styles.panelCard}>
              <p className={styles.panelTitle}>{t('faqFastAnswersTitle', language)}</p>
              <ul className={styles.panelList}>
                <li>{t('faqQuestion1', language)}</li>
                <li>{t('faqQuestion2', language)}</li>
                <li>{t('faqQuestion3', language)}</li>
              </ul>
            </div>
          </aside>
        </section>

        {/* FAQ Grid */}
        <section className={styles.featuresSection} aria-labelledby="faq-list-title">
          <div className={styles.featuresInner}>
            <h2 id="faq-list-title">{t('faqQuickTitle', language)}</h2>
            <p className={styles.featuresSub}>{t('faqFastAnswersBody', language)}</p>

            <div className={styles.featureGrid}>
              {FAQ_ITEMS.map((item) => (
                <article key={item.questionKey} className={`card ${styles.featureCard}`}>
                  <div className={styles.featureIcon} aria-hidden="true">❔</div>
                  <h3>{t(item.questionKey, language)}</h3>
                  <p className={styles.cardBody}>{t(item.answerKey, language)}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* Supplementary Quick Cards */}
        <section className={styles.sectionBlock} aria-labelledby="faq-cards-title">
          <div className={styles.sectionHeading}>
            <h2 id="faq-cards-title">{t('faqFastAnswersTitle', language)}</h2>
            <p className={styles.cardBody}>{t('faqFastAnswersBody', language)}</p>
          </div>

          <div className={styles.featureGrid}>
            {FAQ_CARDS.map((c, i) => (
              <article key={i} className={`card ${styles.featureCard}`}>
                <div className={styles.featureIcon} aria-hidden="true">{c.icon}</div>
                <h3>{c.titleKey ? t(c.titleKey as string, language) : c.title}</h3>
                <p className={styles.cardBody}>{t(c.descKey as string, language) || c.descKey}</p>
              </article>
            ))}
          </div>
        </section>

        <Footer />
      </main>
    </>
  );
}
