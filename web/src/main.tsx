import { createRoot } from 'react-dom/client'
import { useEffect, useState } from 'react'

const API = import.meta.env.VITE_API ?? 'http://localhost:8100'
type Product = { id: number; title: string; brand: string; price: number; merchant_rating: number }
type Resp = { query: string; facets: { brand: Record<string, number> }; results: Product[] }

function useDebounced<T>(v: T, ms: number) {
  const [d, setD] = useState(v)
  useEffect(() => { const t = setTimeout(() => setD(v), ms); return () => clearTimeout(t) }, [v, ms])
  return d
}

function App() {
  const [q, setQ] = useState(''), [brand, setBrand] = useState<string | null>(null)
  const [data, setData] = useState<Resp | null>(null), [err, setErr] = useState('')
  const dq = useDebounced(q, 200)

  useEffect(() => {
    if (!dq.trim()) { setData(null); return }
    const ctl = new AbortController()          // a newer keystroke cancels the older request, so stale results never overwrite fresh ones
    const params = new URLSearchParams({ q: dq, limit: '12' }); if (brand) params.set('brand', brand)
    fetch(`${API}/search?${params}`, { signal: ctl.signal }).then((r) => r.json()).then((j) => { setData(j); setErr('') })
      .catch((e) => { if (e.name !== 'AbortError') setErr('Search failed') })
    return () => ctl.abort()
  }, [dq, brand])

  return (
    <main style={{ fontFamily: 'system-ui', maxWidth: 720, margin: '2rem auto' }}>
      <h1>Shop</h1>
      <input aria-label="search" value={q} onChange={(e) => { setQ(e.target.value); setBrand(null) }} placeholder="Search products" style={{ width: '100%', padding: 8 }} />
      {err && <p role="alert">{err}</p>}
      {data && (<>
        <div aria-label="brands">{Object.entries(data.facets.brand).map(([b, n]) => (
          <button key={b} aria-pressed={brand === b} onClick={() => setBrand(brand === b ? null : b)}>{b} ({n})</button>))}</div>
        {data.results.length === 0 ? <p>No results for “{data.query}”</p> :
          <ul>{data.results.map((p) => <li key={p.id} data-testid="result">{p.title} — ${p.price.toFixed(2)} · {p.merchant_rating}★</li>)}</ul>}
      </>)}
    </main>
  )
}
createRoot(document.getElementById('root')!).render(<App />)
