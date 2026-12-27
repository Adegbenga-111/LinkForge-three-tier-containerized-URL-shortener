import { useEffect, useState } from 'react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const REDIRECT = import.meta.env.VITE_REDIRECT_URL || 'http://localhost:8081'
const ANALYTICS = import.meta.env.VITE_ANALYTICS_URL || 'http://localhost:8082'

export default function App() {
  const [url, setUrl] = useState('')
  const [created, setCreated] = useState(null)
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function loadStats() {
    try {
      const response = await fetch(`${ANALYTICS}/stats`)
      if (response.ok) setStats(await response.json())
    } catch { /* Analytics is optional during initial startup. */ }
  }

  useEffect(() => { loadStats() }, [])

  async function submit(event) {
    event.preventDefault()
    setError('')
    setCreated(null)
    setBusy(true)
    try {
      const response = await fetch(`${API}/api/urls`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ original_url: url })
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Could not shorten this URL')
      setCreated(data)
      setUrl('')
      await loadStats()
    } catch (err) {
      setError(err.message || 'Network error. Is the API running?')
    } finally {
      setBusy(false)
    }
  }

  const shortLink = created ? `${REDIRECT}/${created.code}` : ''

  return <main className="shell">
    <nav><div className="brand"><span className="brand-mark">↗</span> LinkForge</div><span className="nav-tag">CLOUD-NATIVE URL PLATFORM</span></nav>
    <section className="hero">
      <p className="eyebrow">SIMPLE LINKS. USEFUL INSIGHTS.</p>
      <h1>Make every link<br/><span>go further.</span></h1>
      <p className="sub">Create short, shareable links and track clicks from one clean dashboard.</p>
    </section>
    <section className="panel">
      <form onSubmit={submit}>
        <label htmlFor="url">Paste your long URL</label>
        <div className="input-row">
          <input id="url" type="url" required placeholder="https://example.com/your/very/long/link" value={url} onChange={e => setUrl(e.target.value)} />
          <button disabled={busy}>{busy ? 'Creating…' : 'Shorten link ↗'}</button>
        </div>
      </form>
      {error && <p className="error">{error}</p>}
      {created && <div className="result">
        <div><small>YOUR SHORT LINK</small><a href={shortLink} target="_blank" rel="noreferrer">{shortLink}</a></div>
        <button
type="button"
className="copy"
  onClick={async () => {
    try {
      await navigator.clipboard.writeText(shortLink)
      alert('Link copied successfully!')
    } catch {
      window.prompt('Copy your short link:', shortLink)
    }
  }}
>
  Copy link
</button>
      </div>}
    </section>
    <section className="stats">
      <div className="section-heading"><div><p className="eyebrow">OVERVIEW</p><h2>Link activity</h2></div><button className="refresh" onClick={loadStats}>↻ Refresh</button></div>
      <div className="stat-grid">
        <article><span>Total links</span><strong>{stats?.total_links ?? '—'}</strong></article>
        <article><span>Total clicks</span><strong>{stats?.total_clicks ?? '—'}</strong></article>
        <article><span>Platform</span><strong className="platform">Active</strong></article>
      </div>
      <p className="note">Starter dashboard metrics. Add authentication and per-link analytics before public production use.</p>
    </section>
    <footer>LinkForge · Multi-language cloud infrastructure project</footer>
  </main>
}
