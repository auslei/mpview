import type { Metadata } from 'next'
import { Archivo, IBM_Plex_Mono, Instrument_Sans } from 'next/font/google'
import Link from 'next/link'
import { SITE_URL } from '@/lib/data.ts'
import './globals.css'

const display = Archivo({ subsets: ['latin'], axes: ['wdth'], variable: '--font-display' })
const body = Instrument_Sans({ subsets: ['latin'], variable: '--font-body' })
const mono = IBM_Plex_Mono({ subsets: ['latin'], weight: ['400', '500'], variable: '--font-mono' })

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: 'MPView: what did your MP do before politics?', template: '%s · MPView' },
  description:
    'See the jobs Victorian state MPs held before entering parliament, inside and outside politics. Public facts only, every one sourced.',
  openGraph: { type: 'website', siteName: 'MPView' },
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-AU" className={`${display.variable} ${body.variable} ${mono.variable}`}>
      <body>
        <a href="#main" className="skip">Skip to content</a>
        <header className="site-head">
          <Link href="/" className="wordmark">MPView</Link>
          <nav aria-label="Main">
            <Link href="/">Victoria</Link>
            <Link href="/method/">How it works</Link>
          </nav>
        </header>
        <main id="main">{children}</main>
        <footer className="site-foot">
          <p>
            Public sources only: the Victorian Electoral Commission, Parliament of Victoria and Wikipedia. Each fact
            links to its source.
          </p>
          <p>
            Spotted a mistake? <a href="https://github.com/auslei/mpview/issues">Report it on GitHub</a>.
          </p>
        </footer>
      </body>
    </html>
  )
}
