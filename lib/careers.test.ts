import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  cardFacts,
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

test('inParliamentSince takes the earliest parliament start, or null', () => {
  const jobs = [job({ type: 'parliament', start_year: '2022' }), job({ type: 'parliament', start_year: '2014' }),
    job({ type: 'outside', start_year: '1990' })]
  assert.equal(inParliamentSince(jobs), 2014)
  assert.equal(inParliamentSince([job({ type: 'parliament' })]), null)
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
    'Inaugural speech, Hansard')
  assert.equal(sourceLabel('https://www.parliament.vic.gov.au/members/jo/'), 'Parliament of Victoria profile')
  assert.equal(sourceLabel('https://www.example.org/a'), 'example.org')
})

test('cardFacts puts outside roles first and ends with the parliament year', () => {
  const jobs = [job({ type: 'staffer', title: 'Adviser' }), job({ title: 'Lawyer', employer: 'Firm' }),
    job({ title: 'Journalist' }), job({ title: 'Farmer' }), job({ type: 'parliament', start_year: '2014' })]
  assert.deepEqual(cardFacts(jobs), ['Lawyer, Firm', 'Journalist', 'In parliament since 2014'])
})

test('cardFacts without a parliament year shows up to three roles, politics after outside', () => {
  const jobs = [job({ type: 'staffer', title: 'Adviser' }), job({ title: 'Lawyer' })]
  assert.deepEqual(cardFacts(jobs), ['Lawyer', 'Adviser'])
  assert.deepEqual(cardFacts([]), [])
})
