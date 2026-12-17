import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { Photo } from '@/components/MpCard.tsx'
import { RoleCaption, RoleStrip } from '@/components/RoleStrip.tsx'
import { countedJobs, type Job, type JobType, sourceLabel, yearSpan } from '@/lib/careers.ts'
import { loadVic } from '@/lib/data.ts'

type Props = { params: Promise<{ id: string }> }

const TYPE_LABEL: Record<JobType, string> = {
  outside: 'Outside politics',
  staffer: 'Political staff',
  party: 'Party job',
  union: 'Union job',
  parliament: 'Parliament',
}

export const dynamicParams = false

export function generateStaticParams() {
  return loadVic().mps.map((m) => ({ id: m.mp_id }))
}

function findMp(id: string) {
  return loadVic().mps.find((m) => m.mp_id === id)
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const mp = findMp((await params).id)
  if (!mp) return {}
  const jobsWord = (n: number) => `${n} ${n === 1 ? 'job' : 'jobs'}`
  const facts = mp.facts.length ? ` ${mp.facts.join('. ')}.` : ''
  const summary = mp.jobs.length
    ? `${jobsWord(mp.counts.outside)} outside politics and ${mp.counts.politics} in politics before parliament.${facts}`
    : 'Career before parliament not collected yet.'
  return {
    title: `${mp.name}, MP for ${mp.district}: career before parliament`,
    description: `${mp.name} (${mp.party}), Victorian MP for ${mp.district}. ${summary}`,
    alternates: { canonical: `/mp/${mp.mp_id}/` },
  }
}

function JobItem({ job }: { job: Job }) {
  const years = yearSpan(job)
  return (
    <li className={`job job--${job.type}`}>
      <div className="job__line">
        <span className="job__title">{job.title}</span>
        {years && <span className="job__years">{years}</span>}
      </div>
      {job.employer && <p className="job__employer">{job.employer}</p>}
      <p className="job__type">{TYPE_LABEL[job.type]}</p>
      <blockquote className="job__quote">
        <p>“{job.source_quote}”</p>
        <footer>
          Source: <a href={job.source_url}>{sourceLabel(job.source_url)}</a>
        </footer>
      </blockquote>
    </li>
  )
}

export default async function MpPage({ params }: Props) {
  const mp = findMp((await params).id)
  if (!mp) notFound()
  const before = countedJobs(mp.jobs)
  const parliament = mp.jobs.filter((j) => j.type === 'parliament')

  return (
    <article className="mp">
      <p className="crumbs">
        <Link href="/">Victoria</Link> / <Link href={`/district/${mp.district_id}/`}>{mp.district}</Link>
      </p>
      <header className="mp__head">
        <Photo mp={mp} size={120} />
        <div>
          <h1>{mp.name}</h1>
          <p className="meta">{mp.party} · Member for <Link href={`/district/${mp.district_id}/`}>{mp.district}</Link></p>
        </div>
      </header>

      {mp.jobs.length === 0 ? (
        <section className="mp__empty">
          <h2>Career not collected yet</h2>
          <p>
            We haven’t gathered {mp.name}’s jobs before parliament yet.{' '}
            {mp.profile_url && <>Their <a href={mp.profile_url}>Parliament of Victoria profile</a> may help in the meantime. </>}
            Know a public source? <a href="https://github.com/auslei/mpview/issues">Send it to us on GitHub</a>.
          </p>
        </section>
      ) : (
        <>
          <section className="mp__summary" aria-label="Summary">
            <RoleStrip counts={mp.counts} size="lg" />
            <p><RoleCaption counts={mp.counts} /></p>
            {mp.careerPolitician && <p className="stamp">Career politician</p>}
            {mp.since && <p className="since">In parliament since <span className="mono">{mp.since}</span></p>}
          </section>
          <section>
            <h2>Before parliament</h2>
            {before.length ? <ol className="jobs">{before.map((j, i) => <JobItem key={i} job={j} />)}</ol>
              : <p className="empty">No jobs before parliament found in public sources.</p>}
          </section>
          {parliament.length > 0 && (
            <section>
              <h2>In parliament</h2>
              <ol className="jobs">{parliament.map((j, i) => <JobItem key={i} job={j} />)}</ol>
            </section>
          )}
          <p className="note">
            Jobs are listed as the sources give them. A blank or “?” year means the source doesn’t say.{' '}
            <Link href="/method/">How we count</Link>.
          </p>
        </>
      )}
    </article>
  )
}
