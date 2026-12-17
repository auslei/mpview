'use client'

import Link from 'next/link'
import { useState } from 'react'
import type { RoleCounts } from '@/lib/careers.ts'
import { RoleStrip } from './RoleStrip.tsx'

export type MpRow = {
  mp_id: string
  name: string
  district: string
  party: string
  counts: RoleCounts
  collected: boolean
  careerPolitician: boolean
}

/** Searchable list of every MP, one ballot-style row each. */
export function MpList({ rows }: { rows: MpRow[] }) {
  const [query, setQuery] = useState('')
  const q = query.trim().toLowerCase()
  const shown = q ? rows.filter((r) => `${r.name} ${r.district} ${r.party}`.toLowerCase().includes(q)) : rows
  return (
    <section aria-labelledby="find">
      <label id="find" htmlFor="search" className="label">Find your MP</label>
      <input
        id="search"
        type="search"
        className="search"
        placeholder="Name, district or party"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        autoComplete="off"
      />
      <p className="count" aria-live="polite">
        {q ? `${shown.length} of ${rows.length} MPs` : `All ${rows.length} MPs, by district`}
      </p>
      {shown.length === 0 ? (
        <p className="empty">No MP, district or party matches “{query.trim()}”. Try a suburb’s district name.</p>
      ) : (
        <ol className="rows">
          {shown.map((r) => (
            <li key={r.mp_id}>
              <Link href={`/mp/${r.mp_id}/`} className="row">
                <span className="row__district">{r.district}</span>
                <span className="row__name">{r.name}</span>
                <span className="row__party">{r.party}</span>
                <span className="row__strip">
                  {r.collected ? <RoleStrip counts={r.counts} /> : <span className="pending">Not collected yet</span>}
                  {r.careerPolitician && <span className="tag">Career politician</span>}
                </span>
              </Link>
            </li>
          ))}
        </ol>
      )}
    </section>
  )
}
