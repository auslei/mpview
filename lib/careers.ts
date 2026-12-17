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

const JOB_TYPES: ReadonlySet<string> = new Set(['parliament', 'staffer', 'party', 'union', 'outside'])

/** Return a problem with a jobs.csv row, or null if it's usable. Guards the build against typos. */
export function jobProblem(job: Job): string | null {
  if (!JOB_TYPES.has(job.type)) return `unknown type "${job.type}"`
  try {
    new URL(job.source_url)
  } catch {
    return `bad source_url "${job.source_url}"`
  }
  return null
}

const endYear = (j: Job) => (j.end_year === 'present' ? Infinity : Number(j.end_year))

/** True if the job started strictly inside a parliament term (held while already an MP). */
function heldWhileMp(job: Job, terms: Job[]): boolean {
  if (!job.start_year) return false
  const start = Number(job.start_year)
  return terms.some((t) => t.start_year && t.end_year && start > Number(t.start_year) && start < endYear(t))
}

/** Jobs that count: not parliament itself, and not started while already an MP. */
export function countedJobs(jobs: Job[]): Job[] {
  const terms = jobs.filter((j) => j.type === 'parliament')
  return jobs.filter((j) => j.type !== 'parliament' && !heldWhileMp(j, terms))
}

/** Count jobs outside parliament. Parliament rows and jobs held while an MP are not counted. */
export function roleCounts(jobs: Job[]): RoleCounts {
  const counts = { outside: 0, politics: 0 }
  for (const job of countedJobs(jobs)) {
    if (POLITICS_TYPES.has(job.type)) counts.politics++
    else counts.outside++
  }
  return counts
}

export function isCareerPolitician({ outside, politics }: RoleCounts): boolean {
  const total = outside + politics
  return total > 0 && politics / total >= CAREER_POLITICIAN_SHARE
}

/** Start of the current unbroken stint in parliament (state or federal). Terms that touch or
 * overlap join up; a gap starts a new stint. Null if there's no current term with a start year. */
export function inParliamentSince(jobs: Job[]): number | null {
  const terms = jobs.filter((j) => j.type === 'parliament' && j.start_year)
    .sort((a, b) => Number(a.start_year) - Number(b.start_year))
  const current = terms.findLastIndex((t) => t.end_year === 'present')
  if (current < 0) return null
  let since = Number(terms[current].start_year)
  for (let i = current - 1; i >= 0; i--) {
    if (terms[i].end_year === '' || endYear(terms[i]) < since) break
    since = Math.min(since, Number(terms[i].start_year))
  }
  return since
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
  if (url.includes('/hansard/')) return 'Hansard, Parliament of Victoria'
  if (url.includes('parliament.vic.gov.au/members/')) return 'Parliament of Victoria profile'
  return new URL(url).hostname.replace(/^www\./, '')
}

/** Up to three plain facts for the MP card: outside roles first, then political ones,
 * then the parliament start year. */
export function cardFacts(jobs: Job[]): string[] {
  const label = (j: Job) => (j.employer ? `${j.title}, ${j.employer}` : j.title)
  const before = countedJobs(jobs)
  const ordered = [...before.filter((j) => !POLITICS_TYPES.has(j.type)), ...before.filter((j) => POLITICS_TYPES.has(j.type))]
  const since = inParliamentSince(jobs)
  const facts = ordered.slice(0, since ? 2 : 3).map(label)
  if (since) facts.push(`In parliament since ${since}`)
  return facts
}
