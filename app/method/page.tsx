import type { Metadata } from 'next'
import { RoleStrip } from '@/components/RoleStrip.tsx'
import { CAREER_POLITICIAN_SHARE } from '@/lib/careers.ts'

export const metadata: Metadata = {
  title: 'How it works',
  description: 'How MPView collects MP careers, what counts as a job in politics, and where the facts come from.',
}

export default function Method() {
  const line = Math.round(CAREER_POLITICIAN_SHARE * 100)
  return (
    <article className="prose">
      <h1>How it works</h1>

      <h2>What we count</h2>
      <p>
        Each square is one job an MP held before entering parliament. We count jobs, not years, because most public
        sources say what someone did but not when.
      </p>
      <p className="example">
        <RoleStrip counts={{ outside: 3, politics: 2 }} size="lg" />
        <span>3 jobs outside politics, 2 in politics</span>
      </p>
      <ul>
        <li><strong>In politics:</strong> political staff (adviser, electorate officer, chief of staff), paid party jobs and union jobs.</li>
        <li><strong>Outside politics:</strong> everything else, including business, law, teaching, the public service, media, sport and local council.</li>
        <li><strong>Not counted:</strong> school and holiday jobs, unpaid volunteering, and roles held while already an MP.</li>
      </ul>
      <p>
        We call an MP a <strong>career politician</strong> when {line}% or more of their counted jobs were in politics.
        It’s a label for a pattern, not a judgement.
      </p>

      <h2>Where the facts come from</h2>
      <ul>
        <li><strong>Victorian Electoral Commission:</strong> who won each district at the 2026 election.</li>
        <li><strong>Parliament of Victoria:</strong> member profiles and inaugural speeches.</li>
        <li><strong>Wikipedia:</strong> used only when the article clearly matches the MP.</li>
      </ul>
      <p>
        Every job links to its source and shows the words it’s based on. If a source doesn’t give a year, we leave it
        blank rather than guess. If we found nothing, the page says so.
      </p>

      <h2>How it’s put together</h2>
      <p>
        Scripts collect the public text. An AI model drafts the list of jobs from that text, and a person checks each one
        against its quote before it goes live.
      </p>

      <h2>Corrections</h2>
      <p>
        If something is wrong or missing, <a href="https://github.com/auslei/mpview/issues">tell us on GitHub</a> with a
        link to a public source.
      </p>
    </article>
  )
}
