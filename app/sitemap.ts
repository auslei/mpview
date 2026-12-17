import type { MetadataRoute } from 'next'
import { loadVic, SITE_URL } from '@/lib/data.ts'

export const dynamic = 'force-static'

export default function sitemap(): MetadataRoute.Sitemap {
  const { mps, districts } = loadVic()
  return [
    { url: `${SITE_URL}/`, priority: 1 },
    { url: `${SITE_URL}/method/`, priority: 0.3 },
    ...mps.map((m) => ({ url: `${SITE_URL}/mp/${m.mp_id}/`, priority: 0.8 })),
    ...districts.map((d) => ({ url: `${SITE_URL}/district/${d.district_id}/`, priority: 0.6 })),
  ]
}
