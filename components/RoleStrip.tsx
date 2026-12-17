import type { RoleCounts } from '@/lib/careers.ts'

/** One ballot-paper square per job before parliament: filled = outside politics, hatched = in politics. */
export function RoleStrip({ counts, size = 'sm' }: { counts: RoleCounts; size?: 'sm' | 'lg' }) {
  const { outside, politics } = counts
  const label = `${outside} ${outside === 1 ? 'job' : 'jobs'} outside politics, ${politics} in politics`
  return (
    <span className={`strip strip--${size}`} role="img" aria-label={label}>
      {Array.from({ length: outside }, (_, i) => <span key={`o${i}`} className="box box--outside" />)}
      {Array.from({ length: politics }, (_, i) => <span key={`p${i}`} className="box box--politics" />)}
    </span>
  )
}

export function RoleCaption({ counts }: { counts: RoleCounts }) {
  return (
    <span className="caption">
      <span className="key key--outside" aria-hidden /> {counts.outside} outside politics
      <span className="sep" aria-hidden>·</span>
      <span className="key key--politics" aria-hidden /> {counts.politics} in politics
    </span>
  )
}
