import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'
import { useAuth } from './auth'
import { ReviewForm } from './trust'

const get = (url) => async () => (await api.get(url)).data
const label = (v) => v.replaceAll('_', ' ')

export function RequestBox({ listing }) {
  const { user } = useAuth()
  const [message, setMessage] = useState('')
  const exchange = listing.listing_type === 'exchange'
  const mine = useQuery({ queryKey: ['mine'], queryFn: get('/listings/mine/'), enabled: Boolean(user) && exchange, gcTime: 0 })
  if (listing.is_owner || listing.status !== 'available') return null
  if (!user) return <p><Link to="/login">Log in</Link> to request this pair.</p>

  const send = async (e) => {
    e.preventDefault()
    const body = { listing: listing.id, ...Object.fromEntries(new FormData(e.target)) }
    try {
      await api.post(exchange ? '/requests/' : '/orders/', body)
      setMessage('Request sent. Track it under Requests.')
    } catch (err) {
      setMessage(errorText(err))
    }
  }

  return (
    <form onSubmit={send}>
      {exchange && (
        <label>Your pair to offer
          <select name="offered" required>
            {mine.data?.filter((l) => l.status === 'available').map((l) => <option key={l.id} value={l.id}>{l.title}</option>)}
          </select>
        </label>
      )}
      <input name="message" placeholder="Message (optional)" maxLength="300" />
      <button>{exchange ? 'Request exchange' : listing.listing_type === 'free' ? 'Request this pair' : 'Buy'}</button>
      <p role="status">{message}</p>
    </form>
  )
}

export default function Requests() {
  const [box, setBox] = useState('received')
  const [error, setError] = useState('')
  const list = useQuery({
    queryKey: ['requests', box],
    queryFn: async () => {
      const [ex, orders] = await Promise.all([get(`/requests/?box=${box}`)(), get(`/orders/?box=${box}`)()])
      return [...ex.map((r) => ({ ...r, url: `/requests/${r.id}/respond/` })), ...orders.map((r) => ({ ...r, url: `/orders/${r.id}/status/` }))]
    },
    refetchInterval: 10000,
  })

  const act = async (r, action) => {
    const note = action === 'counter' ? new FormData(document.getElementById(r.url)).get('note') : ''
    try {
      await api.patch(r.url, { action, note })
      setError('')
    } catch (err) {
      setError(errorText(err))
    }
    list.refetch()
  }

  return (
    <section>
      <h2>Requests</h2>
      <p>
        <button disabled={box === 'received'} onClick={() => setBox('received')}>Received</button>{' '}
        <button disabled={box === 'sent'} onClick={() => setBox('sent')}>Sent</button>
      </p>
      <p role="alert">{error}</p>
      {list.data?.length === 0 && <p>No {box} requests yet.</p>}
      {list.data?.map((r) => (
        <article key={r.url}>
          <h3><Link to={`/listings/${r.listing}`}>{r.title}</Link>: {label(r.status)}</h3>
          <p>{box === 'sent' ? `To ${r.to_user}` : `From ${r.from_user}`}. {r.message}</p>
          {r.offered && <p>Offered in exchange: <Link to={`/listings/${r.offered.id}`}>{r.offered.title}</Link></p>}
          {r.counter_note && <p>Counter-offer: {r.counter_note}</p>}
          {r.actions.includes('counter') && <form id={r.url} onSubmit={(e) => e.preventDefault()}><input name="note" placeholder="Counter-offer note" maxLength="300" /></form>}
          {r.actions.map((a) => <button key={a} onClick={() => act(r, a)}>{label(a)}</button>)}
          {box === 'sent' && r.status === 'completed' && <ReviewForm kind={r.url.startsWith('/orders') ? 'order' : 'exchange'} id={r.id} />}
        </article>
      ))}
    </section>
  )
}
