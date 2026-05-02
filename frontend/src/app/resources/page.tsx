'use client';

import Link from 'next/link';
import SiteHeader from '@/components/layout/SiteHeader';
import Footer from '@/components/layout/Footer';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';
import styles from '../public-page.module.css';

const RESOURCES = [
  {
    href: 'https://voters.eci.gov.in/',
    labelKey: 'resourcePortalLabel',
    descriptionKey: 'resourcePortalDesc',
    icon: '�',
  },
  {
    href: 'https://eci.gov.in/',
    labelKey: 'resourceCommissionLabel',
    descriptionKey: 'resourceCommissionDesc',
    icon: '🏛️',
  },
  {
    href: 'https://www.eci.gov.in/voters-services-portal/',
    labelKey: 'resourceRegisterLabel',
    descriptionKey: 'resourceRegisterDesc',
    icon: '✍️',
  },
  {
    href: 'tel:1950',
    labelKey: 'resourceHelpLineLabel',
    descriptionKey: 'resourceHelpLineDesc',
    icon: '☎️',
  },
];

export default function ResourcesPage() {
  const { language } = useLanguage();

  return (
    <>
      <SiteHeader />
      <main id="main-content" role="main" className={styles.pageShell}>
        <section className={`card ${styles.heroCard}`} aria-labelledby="resources-title">
          <div className={styles.heroCopy}>
            <span className="hero-badge" aria-hidden="true">📚 {t('resources', language) || 'Resources'}</span>
            <h1 id="resources-title">{t('resourcesTitle', language)}</h1>
            <p className={styles.heroIntro}>{t('resourcesIntro', language)}</p>
            <div className={styles.heroActions}>
              <Link href="/assistant" className="btn btn-primary btn-lg">{t('checkEligibility', language)}</Link>
              <Link href="/faq" className="btn btn-secondary btn-lg">{t('navFaq', language)}</Link>
            </div>
          </div>

          <aside className={styles.heroStack} aria-hidden="true">
            <div className={styles.panelCard}>
              <p className={styles.panelTitle}>{t('resourcesQuickTitle', language)}</p>
              <ul className={styles.panelList}>
                <li>{t('resourcePortalLabel', language)}</li>
                <li>{t('resourceCommissionLabel', language)}</li>
                <li>{t('resourceHelpLineLabel', language)}</li>
              </ul>
            </div>
          </aside>
        </section>

        {/* Resources Grid */}
        <section className={styles.featuresSection} aria-labelledby="resources-list-title">
          <div className={styles.featuresInner}>
            <h2 id="resources-list-title">{t('resourcesGridTitle', language)}</h2>
            <p className={styles.featuresSub}>{t('resourcesQuickBody', language)}</p>

            <div className={styles.featureGrid}>
              {RESOURCES.map((resource) => (
                <article key={resource.href} className={`card ${styles.featureCard}`}>
                  <div className={styles.featureIcon} aria-hidden="true">{resource.icon}</div>
                  <h3>{t(resource.labelKey, language)}</h3>
                  <p className={styles.cardBody}>{t(resource.descriptionKey, language)}</p>
                  <a
                    href={resource.href}
                    target={resource.href.startsWith('http') ? '_blank' : undefined}
                    rel={resource.href.startsWith('http') ? 'noopener noreferrer' : undefined}
                    className={styles.resourceLink}
                  >
                    {resource.href.startsWith('tel:') ? 'Call 1950' : 'Visit →'}
                  </a>
                </article>
              ))}
            </div>
          </div>
        </section>

        <Footer />
      </main>
    </>
  );
}
