/** Counting rules for MP careers. Pure functions: no file access, so they're easy to test. */

export type JobType = 'parliament' | 'staffer' | 'party' | 'union' | 'outside'

export type Job = {
  mp_id: string
  title: string
  employer: string
  start_year: string
  end_year: string
  type: JobType
  source_url: string
  source_quote: string
}

/** Job types that count as "in politics". Remove 'union' here to count union jobs as outside. */
export const POLITICS_TYPES: ReadonlySet<JobType> = new Set(['staffer', 'party', 'union'])

/** An MP is flagged a career politician when at least this share of counted roles is political. */
export const CAREER_POLITICIAN_SHARE = 0.7

export type RoleCounts = { outside: number; politics: number }

/** Count jobs held before parliament. Parliament rows are not counted. */
export function roleCounts(jobs: Job[]): RoleCounts {
  const counts = { outside: 0, politics: 0 }
  for (const job of jobs) {
    if (job.type === 'parliament') continue
    if (POLITICS_TYPES.has(job.type)) counts.politics++
    else counts.outside++
  }
  return counts
}

export function isCareerPolitician({ outside, politics }: RoleCounts): boolean {
  const total = outside + politics
  return total > 0 && politics / total >= CAREER_POLITICIAN_SHARE
}

/** Earliest year in any parliament, or null if no parliament row has a start year. */
export function inParliamentSince(jobs: Job[]): number | null {
  const years = jobs.filter((j) => j.type === 'parliament' && j.start_year).map((j) => Number(j.start_year))
  return years.length ? Math.min(...years) : null
}

/** "2005–2018", "2014–present", "2005–?", "?–2019", or "" when no years are known. */
export function yearSpan(job: Job): string {
  const { start_year: start, end_year: end } = job
  if (!start && !end) return ''
  if (start && start === end) return start
  return `${start || '?'}–${end || '?'}`
}

/** Short label for a source URL. */
export function sourceLabel(url: string): string {
  if (url.includes('wikipedia.org')) return 'Wikipedia'
  if (url.includes('/hansard/')) return 'Inaugural speech, Hansard'
  if (url.includes('parliament.vic.gov.au/members/')) return 'Parliament of Victoria profile'
  return new URL(url).hostname.replace(/^www\./, '')
}

/** Up to three plain facts for the MP card: outside roles first, then political ones,
 * then the parliament start year. */
export function cardFacts(jobs: Job[]): string[] {
  const label = (j: Job) => (j.employer ? `${j.title}, ${j.employer}` : j.title)
  const before = jobs.filter((j) => j.type !== 'parliament')
  const ordered = [...before.filter((j) => !POLITICS_TYPES.has(j.type)), ...before.filter((j) => POLITICS_TYPES.has(j.type))]
  const since = inParliamentSince(jobs)
  const facts = ordered.slice(0, since ? 2 : 3).map(label)
  if (since) facts.push(`In parliament since ${since}`)
  return facts
}
