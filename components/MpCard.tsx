import Link from 'next/link'
import type { Mp } from '@/lib/data.ts'
import { RoleCaption, RoleStrip } from './RoleStrip.tsx'

export function Photo({ mp, size }: { mp: Mp; size: number }) {
  if (!mp.photo_url) {
    const words = mp.name.split(/\s+/).filter(Boolean)
    const initials = (words[0][0] + (words.length > 1 ? words[words.length - 1][0] : '')).toUpperCase()
    return <span className="photo photo--blank" style={{ width: size, height: size }} aria-hidden>{initials}</span>
  }
  return <img className="photo" src={mp.photo_url} alt="" width={size} height={size} loading="lazy" />
}

/** The ten-second card: photo, name, the role strip and three facts. */
export function MpCard({ mp }: { mp: Mp }) {
  const collected = mp.jobs.length > 0
  return (
    <article className="card">
      <div className="card__head">
        <Photo mp={mp} size={72} />
        <div>
          <h2 className="card__name"><Link href={`/mp/${mp.mp_id}/`}>{mp.name}</Link></h2>
          <p className="meta">{mp.party} · {mp.district}</p>
        </div>
      </div>
      {collected ? (
        <>
          <RoleStrip counts={mp.counts} size="lg" />
          <p><RoleCaption counts={mp.counts} /></p>
          {mp.careerPolitician && <p className="stamp">Career politician</p>}
          <ul className="facts">{mp.facts.map((f, i) => <li key={i}>{f}</li>)}</ul>
        </>
      ) : (
        <p className="empty">Career not collected yet.</p>
      )}
    </article>
  )
}
