import type { Metadata } from 'next';
import './globals.css';
import { LanguageProvider } from '@/context/LanguageContext';
import SkipNav from '@/components/layout/SkipNav';

export const metadata: Metadata = {
  title: 'Election Education Assistant | Know Your Vote',
  description:
    'A polished civic-tech guide for Indian voters with eligibility checks, registration support, and election-day help.',
  keywords: ['election', 'voter registration', 'India', 'voting', 'Form 6', 'ECI'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <LanguageProvider>
          <SkipNav />
          {children}
        </LanguageProvider>
      </body>
    </html>
  );
}
