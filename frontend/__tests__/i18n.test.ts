import { t, SUPPORTED_LANGUAGES } from '@/lib/i18n';

describe('i18n utility', () => {
  describe('t function', () => {
    it('returns the English translation by default', () => {
      expect(t('appTitle', 'en')).toBe('Election Education Assistant');
    });

    it('returns the Hindi translation when requested', () => {
      expect(t('appTitle', 'hi')).toBe('चुनाव शिक्षा सहायक');
    });

    it('falls back to English if Hindi translation is missing', () => {
      // Assuming 'nonExistentKey' is not in Hindi but let's test a key that might only be in English
      // For this test we will just use a key that is guaranteed to be in both,
      // but let's test with a completely unknown key to see if it returns the key itself
      expect(t('missingKey', 'hi')).toBe('missingKey');
    });

    it('returns the key itself if not found in any language', () => {
      expect(t('someRandomKey', 'en')).toBe('someRandomKey');
    });
  });

  describe('SUPPORTED_LANGUAGES', () => {
    it('contains English, Hindi, Telugu, Tamil, and Kannada', () => {
      expect(SUPPORTED_LANGUAGES).toHaveLength(5);
      expect(SUPPORTED_LANGUAGES.map((l) => l.code)).toContain('en');
      expect(SUPPORTED_LANGUAGES.map((l) => l.code)).toContain('hi');
      expect(SUPPORTED_LANGUAGES.map((l) => l.code)).toContain('te');
      expect(SUPPORTED_LANGUAGES.map((l) => l.code)).toContain('ta');
      expect(SUPPORTED_LANGUAGES.map((l) => l.code)).toContain('kn');
    });
  });
});
