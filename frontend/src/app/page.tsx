'use client';

import Link from 'next/link';

import SiteHeader from '@/components/layout/SiteHeader';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';
import styles from './public-page.module.css';

export default function HomePage() {
  const { language } = useLanguage();

  return (
    <>
      <SiteHeader />

      <main id="main-content" role="main" className={styles.pageShell}>
        <section className={`card ${styles.heroCard}`} aria-labelledby="hero-title">
          <div className={styles.heroCopy}>
            <span className="hero-badge" aria-hidden="true">🇮🇳 {t('civicTechnology', language)}</span>
            <h1 id="hero-title">{t('heroTitle', language)}</h1>
            <p className={styles.heroIntro}>{t('heroSubtitle', language)}</p>
            <div className={styles.heroActions}>
              <Link href="/assistant" className="btn btn-primary btn-lg">{t('getStarted', language)}</Link>
              <Link href="/about" className="btn btn-secondary btn-lg">{t('navAbout', language)}</Link>
            </div>
          </div>

          <aside className={styles.heroStack} aria-hidden="true">
            <div className={styles.panelCard}>
              <span className={styles.panelTitle}>{t('homeOverviewTitle', language)}</span>
              <ul className={styles.panelList}>
                <li>{t('homeOverviewItem1', language)}</li>
                <li>{t('homeOverviewItem2', language)}</li>
                <li>{t('homeOverviewItem3', language)}</li>
              </ul>
            </div>
          </aside>
        </section>

        <section className={styles.sectionBlock} aria-labelledby="gallery-title">
          <div className={styles.sectionHeading}>
            <h2 id="gallery-title">{t('homeGalleryTitle', language) || 'Screenshots & resources'}</h2>
            <p className={styles.cardBody}>{t('homeGalleryIntro', language) || 'Helpful visuals and quick links.'}</p>
          </div>

          <div className={styles.cardGrid}>
            <article className={`card ${styles.resourceCard}`}>
              <h3>{t('homeGalleryCaption1', language) || 'Home screen — get started'}</h3>
              <p className={styles.cardBody}>{t('homeGalleryIntro', language) || 'Quick visual guide and helpful links.'}</p>
            </article>
            <article className={`card ${styles.resourceCard}`}>
              <h3>{t('homeGalleryCaption2', language) || 'Step-by-step registration'}</h3>
              <p className={styles.cardBody}>{t('homeGalleryIntro', language) || 'How the guided flow helps you register.'}</p>
            </article>
            <article className={`card ${styles.resourceCard}`}>
              <h3>{t('homeWhyTitle', language)}</h3>
              <p className={styles.cardBody}>{t('homeWhyBody', language)}</p>
            </article>
            <article className={`card ${styles.resourceCard}`}>
              <h3>{t('homeOverviewTitle', language)}</h3>
              <p className={styles.cardBody}>{t('homeOverviewItem1', language)}</p>
            </article>
          </div>
        </section>

        <section className={styles.sectionBlock} aria-labelledby="features-title">
          <div className={styles.sectionHeading}>
            <h2 id="features-title">{t('homeHighlightsTitle', language)}</h2>
            <p className={styles.cardBody}>{t('homeHighlightsIntro', language)}</p>
          </div>

          <div className={styles.featureGrid}>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>01</div>
              <h3>{t('feature1Title', language)}</h3>
              <p className={styles.cardBody}>{t('feature1Desc', language)}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>02</div>
              <h3>{t('feature2Title', language)}</h3>
              <p className={styles.cardBody}>{t('feature2Desc', language)}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>03</div>
              <h3>{t('feature3Title', language)}</h3>
              <p className={styles.cardBody}>{t('feature3Desc', language)}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>04</div>
              <h3>{t('feature4Title', language)}</h3>
              <p className={styles.cardBody}>{t('feature4Desc', language)}</p>
            </article>
          </div>
        </section>

        <section className={styles.sectionBlock} aria-labelledby="testimonials-title">
          <div className={styles.sectionHeading}>
            <span className={styles.sectionKicker}>{t('homeWhyTitle', language)}</span>
            <h2 id="testimonials-title">{t('homeWhySubtitle', language)}</h2>
            <p className={styles.cardBody}>{t('homeWhyBody', language)}</p>
          </div>

          <div className={styles.featureGrid}>
            <article className={`card ${styles.featureCard}`}>
              <blockquote>
                “{t('testimonial1', language)}”
                <footer style={{ marginTop: '0.5rem', color: 'var(--color-text-secondary)' }}>— {t('testimonialAuthor1', language)}</footer>
              </blockquote>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <blockquote>
                “{t('testimonial2', language)}”
                <footer style={{ marginTop: '0.5rem', color: 'var(--color-text-secondary)' }}>— {t('testimonialAuthor2', language)}</footer>
              </blockquote>
            </article>
          </div>
        </section>

        <footer className="footer" role="contentinfo">
          <div className={styles.footerInner}>
            <p>{t('footer', language)}</p>
            <p className="result-meta">{t('poweredBy', language)}</p>
          </div>
        </footer>
      </main>
    </>
  );
}
