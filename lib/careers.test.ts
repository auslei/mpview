import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  cardFacts,
  countedJobs,
  jobProblem,
  inParliamentSince,
  isCareerPolitician,
  type Job,
  roleCounts,
  sourceLabel,
  yearSpan,
} from './careers.ts'
import { parseCsv } from './csv.ts'

const job = (over: Partial<Job>): Job => ({
  mp_id: 'jo', title: 'Plumber', employer: '', start_year: '', end_year: '',
  type: 'outside', source_url: 'https://en.wikipedia.org/wiki/Jo', source_quote: 'q', ...over,
})

test('parseCsv handles quotes, escaped quotes, commas, newlines and CRLF', () => {
  const text = 'a,b,c\r\n1,"x, y","say ""hi"""\n2,"line1\nline2",\n\n'
  assert.deepEqual(parseCsv(text), [
    { a: '1', b: 'x, y', c: 'say "hi"' },
    { a: '2', b: 'line1\nline2', c: '' },
  ])
})

test('parseCsv: empty input and header only give no rows', () => {
  assert.deepEqual(parseCsv(''), [])
  assert.deepEqual(parseCsv('a,b\n'), [])
})

test('roleCounts skips parliament and splits politics vs outside', () => {
  const jobs = [job({ type: 'outside' }), job({ type: 'staffer' }), job({ type: 'party' }),
    job({ type: 'union' }), job({ type: 'parliament' })]
  assert.deepEqual(roleCounts(jobs), { outside: 1, politics: 3 })
  assert.deepEqual(roleCounts([]), { outside: 0, politics: 0 })
})

test('isCareerPolitician: at the 70% line, below it, and with no roles', () => {
  assert.equal(isCareerPolitician({ outside: 3, politics: 7 }), true)
  assert.equal(isCareerPolitician({ outside: 4, politics: 6 }), false)
  assert.equal(isCareerPolitician({ outside: 0, politics: 0 }), false)
})

const term = (start: string, end: string) => job({ type: 'parliament', start_year: start, end_year: end })

test('inParliamentSince: a gap between terms starts a new stint', () => {
  // Pesutto: 2014-2018, out, back 2022.
  assert.equal(inParliamentSince([term('2014', '2018'), term('2022', 'present')]), 2022)
})

test('inParliamentSince: touching or overlapping terms join up', () => {
  assert.equal(inParliamentSince([term('2022', 'present'), term('2014', '2022')]), 2014)
  assert.equal(inParliamentSince([term('2010', '2014'), term('2014', '2018'), term('2018', 'present')]), 2010)
})

test('inParliamentSince: null with no current term or no start year', () => {
  assert.equal(inParliamentSince([term('2014', '2018')]), null)
  assert.equal(inParliamentSince([term('', 'present')]), null)
  assert.equal(inParliamentSince([]), null)
})

test('countedJobs drops parliament rows and jobs started while an MP, keeps between-term jobs', () => {
  const jobs = [term('2014', '2018'), term('2022', 'present'),
    job({ title: 'Before', start_year: '2010' }),
    job({ title: 'Same year as election', start_year: '2014' }),
    job({ title: 'While MP', start_year: '2016' }),
    job({ title: 'Between terms', start_year: '2019' }),
    job({ title: 'Current term', start_year: '2024' }),
    job({ title: 'Unknown year' })]
  assert.deepEqual(countedJobs(jobs).map((j) => j.title), ['Before', 'Same year as election', 'Between terms', 'Unknown year'])
})

test('jobProblem catches bad types and URLs, passes good rows', () => {
  assert.equal(jobProblem(job({})), null)
  assert.equal(jobProblem(job({ type: 'Union' as never })), 'unknown type "Union"')
  assert.equal(jobProblem(job({ source_url: 'wiki/Jo' })), 'bad source_url "wiki/Jo"')
})

test('yearSpan covers known, unknown and current years', () => {
  assert.equal(yearSpan(job({ start_year: '2005', end_year: '2018' })), '2005–2018')
  assert.equal(yearSpan(job({ start_year: '2014', end_year: 'present' })), '2014–present')
  assert.equal(yearSpan(job({ start_year: '2005' })), '2005–?')
  assert.equal(yearSpan(job({ end_year: '2019' })), '?–2019')
  assert.equal(yearSpan(job({ start_year: '2010', end_year: '2010' })), '2010')
  assert.equal(yearSpan(job({})), '')
})

test('sourceLabel names known sources and falls back to the host', () => {
  assert.equal(sourceLabel('https://en.wikipedia.org/wiki/X'), 'Wikipedia')
  assert.equal(sourceLabel('https://www.parliament.vic.gov.au/parliamentary-activity/hansard/hansard-details/H-1'),
    'Hansard, Parliament of Victoria')
  assert.equal(sourceLabel('https://www.parliament.vic.gov.au/members/jo/'), 'Parliament of Victoria profile')
  assert.equal(sourceLabel('https://www.example.org/a'), 'example.org')
})

test('cardFacts puts outside roles first and ends with the parliament year', () => {
  const jobs = [job({ type: 'staffer', title: 'Adviser' }), job({ title: 'Lawyer', employer: 'Firm' }),
    job({ title: 'Journalist' }), job({ title: 'Farmer' }), term('2014', 'present')]
  assert.deepEqual(cardFacts(jobs), ['Lawyer, Firm', 'Journalist', 'In parliament since 2014'])
})

test('cardFacts without a parliament year shows up to three roles, politics after outside', () => {
  const jobs = [job({ type: 'staffer', title: 'Adviser' }), job({ title: 'Lawyer' })]
  assert.deepEqual(cardFacts(jobs), ['Lawyer', 'Adviser'])
  assert.deepEqual(cardFacts([]), [])
})
