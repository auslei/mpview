import Link from 'next/link'

export default function NotFound() {
  return (
    <article className="prose">
      <h1>Page not found</h1>
      <p>There’s no MP or district at this address. <Link href="/">Find your MP from the full list</Link>.</p>
    </article>
  )
}
