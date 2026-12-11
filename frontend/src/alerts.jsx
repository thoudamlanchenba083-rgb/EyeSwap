import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'

const get = (url) => async () => (await api.get(url)).data

export const useNotifications = (enabled = true) =>
  useQuery({ queryKey: ['notifications'], queryFn: get('/notifications/'), enabled, refetchInterval: 15000 })

export function SaveSearch() {
  const [params] = useSearchParams()
  const [message, setMessage] = useState('')
  const [email, setEmail] = useState(false)
  if (!localStorage.getItem('token')) return null
  const save = async () => {
    try {
      await api.post('/saved-searches/', { params: Object.fromEntries(params), email })
      setMessage('Search saved.')
    } catch (err) {
      setMessage(errorText(err))
    }
  }
  return (
    <p>
      <button onClick={save}>Save this search</button>
      <label><span><input type="checkbox" style={{ width: 'auto' }} checked={email} onChange={(e) => setEmail(e.target.checked)} /> Also email me</span></label>
      <span role="status">{message}</span>
    </p>
  )
}

export function Wish({ listing }) {
  const list = useQuery({ queryKey: ['wishlist'], queryFn: get('/wishlist/'), enabled: Boolean(localStorage.getItem('token')) })
  if (!list.data) return null
  const saved = list.data.some((w) => w.listing === listing)
  const toggle = async () => {
    await api[saved ? 'delete' : 'post'](`/wishlist/${listing}/`)
    list.refetch()
  }
  return <button onClick={toggle}>{saved ? 'Remove from wishlist' : 'Add to wishlist'}</button>
}

export default function Alerts() {
  const notes = useNotifications()
  const wishes = useQuery({ queryKey: ['wishlist'], queryFn: get('/wishlist/') })
  const searches = useQuery({ queryKey: ['searches'], queryFn: get('/saved-searches/') })
  const hasUnread = notes.data?.some((n) => !n.read)

  useEffect(() => {
    if (hasUnread) api.post('/notifications/').then(() => notes.refetch())
  }, [hasUnread])

  const remove = async (id) => {
    await api.delete(`/saved-searches/${id}/`)
    searches.refetch()
  }

  return (
    <section>
      <h2>Notifications</h2>
      {notes.data?.length === 0 && <p>Nothing yet. Save a search on Browse to get alerts.</p>}
      <ul>{notes.data?.map((n) => <li key={n.id}><Link to={`/listings/${n.listing}`}>{n.text}</Link></li>)}</ul>
      <h2>Wishlist</h2>
      <ul>{wishes.data?.map((w) => <li key={w.listing}><Link to={`/listings/${w.listing}`}>{w.title}</Link> ({w.status})</li>)}</ul>
      <h2>Saved searches</h2>
      <ul>{searches.data?.map((s) => <li key={s.id}><Link to={`/?${new URLSearchParams(s.params)}`}>{Object.entries(s.params).map(([k, v]) => `${k.replace('_', ' ')} ${v}`).join(', ')}</Link> <button onClick={() => remove(s.id)}>Delete</button></li>)}</ul>
    </section>
  )
}
