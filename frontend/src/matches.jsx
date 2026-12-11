import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'
import { Eye, SAFETY } from './listings'

export default function Matches() {
  const [tolerance, setTolerance] = useState('0.25')
  const [message, setMessage] = useState('')
  const mine = useQuery({ queryKey: ['rx'], queryFn: async () => (await api.get('/my-prescription/')).data, gcTime: 0 })
  const saved = Boolean(mine.data?.right)
  const matches = useQuery({
    queryKey: ['matches', tolerance],
    queryFn: async () => (await api.get('/matches/', { params: { tolerance } })).data,
    enabled: saved,
    gcTime: 0,
  })

  const save = async (e) => {
    e.preventDefault()
    const form = new FormData(e.target)
    const eye = (side) => Object.fromEntries(['sph', 'cyl', 'axis', 'add'].map((k) => [k, form.get(`${side}_${k}`)]))
    try {
      await api.post('/my-prescription/', { right: eye('right'), left: eye('left') })
      setMessage('Prescription saved.')
      await mine.refetch()
      if (saved) matches.refetch()
    } catch (err) {
      setMessage(errorText(err))
    }
  }

  if (mine.isPending) return <p>Loading…</p>

  // fill the shared inputs with the saved values
  const fill = (form) => {
    if (!form || !saved) return
    for (const side of ['right', 'left'])
      for (const key of ['sph', 'cyl', 'axis', 'add'])
        form.elements[`${side}_${key}`].defaultValue = mine.data[side][key] ?? ''
  }

  return (
    <div className="browse">
      <form onSubmit={save} ref={fill}>
        <h2>My prescription</h2>
        <Eye side="right" />
        <Eye side="left" />
        <button>Save prescription</button>
        <p role="status">{message}</p>
      </form>
      <section>
        <h2>Matches for me</h2>
        <p><strong>{SAFETY}</strong></p>
        <label>Tolerance
          <select value={tolerance} onChange={(e) => setTolerance(e.target.value)}>
            <option value="0">Exact power only</option>
            <option value="0.25">±0.25 (recommended)</option>
            <option value="0.50">±0.50</option>
          </select>
        </label>
        {!saved && <p>Save your prescription to see matches.</p>}
        {matches.isError && <p role="alert">{errorText(matches.error)}</p>}
        {matches.data?.length === 0 && <p>No matching glasses yet. Check back later.</p>}
        <div className="grid">
          {matches.data?.map((l) => (
            <Link key={l.id} to={`/listings/${l.id}`} className="card">
              <img src={l.images[0]} alt="" />
              <strong>{l.title}</strong>
              <span>{l.match} match, {l.city_name}</span>
            </Link>
          ))}
        </div>
      </section>
    </div>
  )
}
