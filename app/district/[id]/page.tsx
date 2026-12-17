import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { MpCard } from '@/components/MpCard.tsx'
import { loadVic } from '@/lib/data.ts'

type Props = { params: Promise<{ id: string }> }

export const dynamicParams = false

export function generateStaticParams() {
  return loadVic().districts.map((d) => ({ id: d.district_id }))
}

function find(id: string) {
  const { districts, mps } = loadVic()
  const district = districts.find((d) => d.district_id === id)
  return district && { district, mp: mps.find((m) => m.district_id === id) }
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const found = find((await params).id)
  if (!found) return {}
  const who = found.mp ? `${found.mp.name} (${found.mp.party})` : 'Its MP'
  return {
    title: `${found.district.name} district: who is the MP?`,
    description: `${who} represents ${found.district.name} in the Victorian Legislative Assembly. See their jobs before parliament.`,
    alternates: { canonical: `/district/${found.district.district_id}/` },
  }
}

export default async function DistrictPage({ params }: Props) {
  const found = find((await params).id)
  if (!found) notFound()
  return (
    <article className="district">
      <p className="crumbs"><Link href="/">Victoria</Link></p>
      <p className="eyebrow">Legislative Assembly district</p>
      <h1>{found.district.name}</h1>
      {found.mp ? <MpCard mp={found.mp} /> : <p className="empty">No MP on record for this district.</p>}
    </article>
  )
}
