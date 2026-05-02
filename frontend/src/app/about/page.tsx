'use client';

import Link from 'next/link';
import SiteHeader from '@/components/layout/SiteHeader';
import { useLanguage } from '@/context/LanguageContext';
import { t } from '@/lib/i18n';
import styles from '../public-page.module.css';

const ABOUT_WORKFLOW_COPY = {
  en: {
    title: 'How the website works',
    intro:
      'The site is designed to move you from language selection to action with a short, predictable flow.',
    step1Title: '1. Choose your language',
    step1Desc: 'Use the language picker in the header and every public page updates instantly.',
    step2Title: '2. Check what applies to you',
    step2Desc: 'Open the assistant to get a simple eligibility path based on your age, state, and status.',
    step3Title: '3. Open the right resource',
    step3Desc: 'Use the FAQ and Resources pages when you want official links, help lines, or extra context.',
  },
  hi: {
    title: 'वेबसाइट कैसे काम करती है',
    intro:
      'यह साइट आपको भाषा चयन से कार्रवाई तक एक छोटे और अनुमानित प्रवाह के साथ आगे बढ़ाने के लिए बनाई गई है।',
    step1Title: '1. अपनी भाषा चुनें',
    step1Desc: 'हेडर में भाषा चयनकर्ता का उपयोग करें और सभी सार्वजनिक पेज तुरंत अपडेट हो जाते हैं।',
    step2Title: '2. अपने लिए क्या लागू है देखें',
    step2Desc: 'अपनी आयु, राज्य और स्थिति के आधार पर सरल पात्रता मार्ग देखने के लिए सहायक खोलें।',
    step3Title: '3. सही संसाधन खोलें',
    step3Desc: 'जब आपको आधिकारिक लिंक, हेल्पलाइन या अतिरिक्त संदर्भ चाहिए हो तो FAQ और Resources पेज उपयोग करें।',
  },
  te: {
    title: 'వెబ్‌సైట్ ఎలా పనిచేస్తుంది',
    intro:
      'భాష ఎంపిక నుండి చర్య వరకు చిన్న, అంచనా వేయగల ప్రవాహంతో మీను నడిపించడానికి ఈ సైట్ రూపొందించబడింది.',
    step1Title: '1. మీ భాషను ఎంచుకోండి',
    step1Desc: 'హెడర్‌లోని భాష ఎంపికను ఉపయోగించండి, అన్ని పబ్లిక్ పేజీలు వెంటనే మారిపోతాయి.',
    step2Title: '2. మీకు ఏది వర్తిస్తుందో చూడండి',
    step2Desc: 'మీ వయస్సు, రాష్ట్రం, మరియు స్థితి ఆధారంగా సులభ అర్హత మార్గాన్ని చూడటానికి సహాయకుడిని తెరవండి.',
    step3Title: '3. సరైన వనరును తెరవండి',
    step3Desc: 'అధికారిక లింకులు, హెల్ప్‌లైన్‌లు లేదా అదనపు సందర్భం కావాలనప్పుడు FAQ మరియు Resources పేజీలను ఉపయోగించండి.',
  },
  ta: {
    title: 'இணையதளம் எப்படி செயல்படுகிறது',
    intro:
      'மொழி தேர்விலிருந்து நடவடிக்கை வரை குறுகிய, கணிக்கக்கூடிய ஓட்டத்தில் உங்களை நகர்த்த இந்த தளம் வடிவமைக்கப்பட்டுள்ளது.',
    step1Title: '1. உங்கள் மொழியைத் தேர்வுசெய்க',
    step1Desc: 'தலையங்கத்தில் உள்ள மொழி தேர்வியைப் பயன்படுத்துங்கள்; அனைத்து பொதுப் பக்கங்களும் உடனே புதுப்பிக்கப்படும்.',
    step2Title: '2. உங்களுக்கு என்ன பொருந்துகிறது என்று பார்க்கவும்',
    step2Desc: 'உங்கள் வயது, மாநிலம், மற்றும் நிலை அடிப்படையில் எளிய தகுதி பாதையைப் பார்க்க உதவியாளரைத் திறக்கவும்.',
    step3Title: '3. சரியான வளத்தைத் திறக்கவும்',
    step3Desc: 'அதிகாரப்பூர்வ இணைப்புகள், உதவி எண்கள், அல்லது கூடுதல் சூழல் தேவைப்படும் போது FAQ மற்றும் Resources பக்கங்களைப் பயன்படுத்தவும்.',
  },
  kn: {
    title: 'ವೆಬ್‌ಸೈಟ್ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ',
    intro:
      'ಭಾಷಾ ಆಯ್ಕೆಯಿಂದ ಕ್ರಮಕ್ಕೆ ಸಾಗಿಸಲು ಈ ಸೈಟ್ ಚಿಕ್ಕ, ಊಹಿಸಬಹುದಾದ ಹರಿವಿನೊಂದಿಗೆ ವಿನ್ಯಾಸಗೊಳಿಸಲಾಗಿದೆ.',
    step1Title: '1. ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆರಿಸಿ',
    step1Desc: 'ಹೆಡರ್‌ನ ಭಾಷಾ ಆಯ್ಕೆಗಾರವನ್ನು ಬಳಸಿ; ಎಲ್ಲಾ ಸಾರ್ವಜನಿಕ ಪುಟಗಳು ತಕ್ಷಣ ನವೀಕರಿಸುತ್ತವೆ.',
    step2Title: '2. ನಿಮಗೆ ಏನು ಅನ್ವಯಿಸುತ್ತದೆ ಎಂದು ನೋಡಿ',
    step2Desc: 'ನಿಮ್ಮ ವಯಸ್ಸು, ರಾಜ್ಯ, ಮತ್ತು ಸ್ಥಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಸರಳ ಅರ್ಹತಾ ಮಾರ್ಗವನ್ನು ನೋಡಲು ಸಹಾಯಕನನ್ನು ತೆರೆಯಿರಿ.',
    step3Title: '3. ಸರಿಯಾದ ಸಂಪನ್ಮೂಲವನ್ನು ತೆರೆಯಿರಿ',
    step3Desc: 'ಅಧಿಕೃತ ಲಿಂಕುಗಳು, ಸಹಾಯವಾಣಿ, ಅಥವಾ ಹೆಚ್ಚುವರಿ ಸಂದರ್ಭ ಬೇಕಾದಾಗ FAQ ಮತ್ತು Resources ಪುಟಗಳನ್ನು ಬಳಸಿ.',
  },
} as const;

export default function AboutPage() {
  const { language } = useLanguage();
  const workflowCopy = ABOUT_WORKFLOW_COPY[language as keyof typeof ABOUT_WORKFLOW_COPY] ?? ABOUT_WORKFLOW_COPY.en;

  return (
    <>
      <SiteHeader />
      <main id="main-content" role="main" className={styles.pageShell}>
        <section className={`card ${styles.heroCard}`} aria-labelledby="about-title">
          <div className={styles.heroCopy}>
            <span className="hero-badge">{t('civicTechnology', language)}</span>
            <h1 id="about-title">{t('aboutTitle', language)}</h1>
            <p className={styles.heroIntro}>{t('aboutIntro', language)}</p>
            <div className={styles.heroActions}>
              <Link href="/assistant" className="btn btn-primary btn-lg">
                {t('checkEligibility', language)}
              </Link>
              <Link href="/faq" className="btn btn-secondary btn-lg">
                {t('navFaq', language)}
              </Link>
            </div>
          </div>

          <aside className={styles.heroStack} aria-label={t('aboutTitle', language)}>
            <div className={styles.panelCard}>
              <span className={styles.panelTitle}>{t('aboutFocusTitle', language)}</span>
              <div className={styles.statGrid}>
                <div className={styles.statCard}>
                  <span className={styles.statValue}>01</span>
                  <span className={styles.statLabel}>{t('aboutPoint1Short', language)}</span>
                </div>
                <div className={styles.statCard}>
                  <span className={styles.statValue}>02</span>
                  <span className={styles.statLabel}>{t('aboutPoint2Short', language)}</span>
                </div>
                <div className={styles.statCard}>
                  <span className={styles.statValue}>03</span>
                  <span className={styles.statLabel}>{t('aboutPoint3Short', language)}</span>
                </div>
              </div>
            </div>
          </aside>
        </section>

        <section className={styles.sectionBlock} aria-labelledby="about-highlights-title">
          <div className={styles.sectionHeading}>
            <span className={styles.sectionKicker}>{t('aboutWhyTitle', language)}</span>
            <h2 id="about-highlights-title">{t('aboutWhySubtitle', language)}</h2>
            <p>{t('aboutWhyBody', language)}</p>
          </div>

          <div className={styles.featureGrid}>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>01</div>
              <h3>{t('aboutPoint1', language)}</h3>
              <p className={styles.cardBody}>{t('heroSubtitle', language)}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>02</div>
              <h3>{t('aboutPoint2', language)}</h3>
              <p className={styles.cardBody}>{t('appSubtitle', language)}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>03</div>
              <h3>{t('aboutPoint3', language)}</h3>
              <p className={styles.cardBody}>{t('aboutPoint3Short', language)}</p>
            </article>
          </div>
        </section>

        <section className={styles.sectionBlock} aria-labelledby="about-workflow-title">
          <div className={styles.sectionHeading}>
            <span className={styles.sectionKicker}>{workflowCopy.title}</span>
            <h2 id="about-workflow-title">{workflowCopy.title}</h2>
            <p>{workflowCopy.intro}</p>
          </div>

          <div className={styles.featureGrid}>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>01</div>
              <h3>{workflowCopy.step1Title}</h3>
              <p className={styles.cardBody}>{workflowCopy.step1Desc}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>02</div>
              <h3>{workflowCopy.step2Title}</h3>
              <p className={styles.cardBody}>{workflowCopy.step2Desc}</p>
            </article>
            <article className={`card ${styles.featureCard}`}>
              <div className={styles.featureIndex}>03</div>
              <h3>{workflowCopy.step3Title}</h3>
              <p className={styles.cardBody}>{workflowCopy.step3Desc}</p>
            </article>
          </div>
        </section>

        <section className={`card ${styles.ctaBand}`} aria-labelledby="about-cta-title">
          <div>
            <span className={styles.sectionKicker}>{t('aboutCtaTitle', language)}</span>
            <h2 id="about-cta-title">{t('aboutCtaTitle', language)}</h2>
            <p>{t('aboutCtaBody', language)}</p>
          </div>
          <div className={styles.ctaActions}>
            <Link href="/assistant" className="btn btn-primary btn-lg">
              {t('getStarted', language)}
            </Link>
            <Link href="/resources" className="btn btn-secondary btn-lg">
              {t('navResources', language)}
            </Link>
          </div>
        </section>
      </main>
    </>
  );
}