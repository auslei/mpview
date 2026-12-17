import { type MpRow, MpList } from '@/components/MpList.tsx'
import { RoleCaption, RoleStrip } from '@/components/RoleStrip.tsx'
import { CAREER_POLITICIAN_SHARE } from '@/lib/careers.ts'
import { loadVic } from '@/lib/data.ts'

export default function Home() {
  const { mps } = loadVic()
  const collected = mps.filter((m) => m.jobs.length > 0)
  const total = collected.reduce(
    (t, m) => ({ outside: t.outside + m.counts.outside, politics: t.politics + m.counts.politics }),
    { outside: 0, politics: 0 },
  )
  const careerPoliticians = collected.filter((m) => m.careerPolitician).length
  const workedOutside = collected.filter((m) => m.counts.outside > 0).length
  const rows: MpRow[] = mps.map((m) => ({
    mp_id: m.mp_id, name: m.name, district: m.district, party: m.party, counts: m.counts,
    collected: m.jobs.length > 0, careerPolitician: m.careerPolitician,
  }))

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Victoria · Legislative Assembly · elected 28 November 2026</p>
        <h1>What did your MP do before politics?</h1>
        <RoleStrip counts={total} size="lg" />
        <p className="hero__key">
          Each square is one job held before parliament, across the {collected.length} MPs collected so far.{' '}
          <RoleCaption counts={total} />
        </p>
        <ul className="hero__facts">
          <li><strong>{workedOutside} of {collected.length}</strong> had at least one job outside politics.</li>
          <li><strong>{careerPoliticians} of {collected.length}</strong> are career politicians: {Math.round(CAREER_POLITICIAN_SHARE * 100)}% or more of their jobs were in politics.</li>
          <li><strong>{collected.length} of {mps.length}</strong> MPs collected so far. The rest are being added.</li>
        </ul>
      </section>
      <MpList rows={rows} />
    </>
  )
}
