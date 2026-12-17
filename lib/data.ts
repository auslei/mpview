/** Loads data/vic/*.csv at build time. Server-only: uses the file system. */
import { readFileSync } from 'node:fs'
import path from 'node:path'
import { cardFacts, inParliamentSince, isCareerPolitician, type Job, jobProblem, roleCounts, type RoleCounts } from './careers.ts'
import { parseCsv } from './csv.ts'

export type District = { district_id: string; name: string }

export type Mp = {
  mp_id: string
  name: string
  district_id: string
  district: string
  party: string
  photo_url: string
  profile_url: string
  jobs: Job[]
  counts: RoleCounts
  careerPolitician: boolean
  since: number | null
  facts: string[]
}

const DATA_DIR = path.join(process.cwd(), 'data', 'vic')

function read(file: string) {
  return parseCsv(readFileSync(path.join(DATA_DIR, file), 'utf8'))
}

let cache: { mps: Mp[]; districts: District[] } | null = null

export function loadVic() {
  if (cache) return cache
  const districts = read('districts.csv') as District[]
  const districtName = new Map(districts.map((d) => [d.district_id, d.name]))
  const jobs = read('jobs.csv') as Job[]
  const raw = read('mps.csv')
  const known = new Set(raw.map((m) => m.mp_id))
  jobs.forEach((job, i) => {
    const problem = known.has(job.mp_id) ? jobProblem(job) : `unknown mp_id "${job.mp_id}"`
    if (problem) throw new Error(`data/vic/jobs.csv line ${i + 2}: ${problem}`)
  })
  const mps: Mp[] = raw.map((m) => {
    const own = jobs.filter((j) => j.mp_id === m.mp_id)
    const counts = roleCounts(own)
    return {
      mp_id: m.mp_id,
      name: m.name,
      district_id: m.district_id,
      district: districtName.get(m.district_id) ?? m.district_id,
      party: m.party,
      photo_url: m.photo_url,
      profile_url: m.profile_url,
      jobs: own,
      counts,
      careerPolitician: isCareerPolitician(counts),
      since: inParliamentSince(own),
      facts: cardFacts(own),
    }
  })
  mps.sort((a, b) => a.district.localeCompare(b.district))
  cache = { mps, districts }
  return cache
}

export const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL ?? 'https://mpview.vercel.app').replace(/\/+$/, '')
