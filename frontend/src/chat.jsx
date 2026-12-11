import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api from './api'

export const useChats = (enabled = true) =>
  useQuery({ queryKey: ['chats'], queryFn: async () => (await api.get('/conversations/')).data, enabled, refetchInterval: 8000 })

export function MessageSeller({ listing }) {
  const navigate = useNavigate()
  const start = async () => {
    const { data } = await api.post('/conversations/', { listing })
    navigate(`/chat/${data.id}`)
  }
  return <button onClick={start}>Message seller</button>
}

export function Inbox() {
  const { data } = useChats()
  return (
    <section>
      <h2>Messages</h2>
      {data?.length === 0 && <p>No conversations yet. Open a listing and message the seller.</p>}
      <ul>{data?.map((c) => <li key={c.id}><Link to={`/chat/${c.id}`}>{c.with}, about {c.title}</Link>{c.unread > 0 && ` (${c.unread} new)`}</li>)}</ul>
    </section>
  )
}

export function Chat() {
  const { id } = useParams()
  const url = `/conversations/${id}/messages/`
  const { data, isError, refetch } = useQuery({ queryKey: ['chat', id], queryFn: async () => (await api.get(url)).data, refetchInterval: 6000 })
  if (isError) return <p>Could not open this conversation.</p>
  if (!data) return <p>Loading…</p>

  const send = async (e) => {
    e.preventDefault()
    const form = e.target
    const text = new FormData(form).get('text').trim()
    if (!text) return
    await api.post(url, { text })
    form.reset()
    refetch()
  }

  return (
    <article>
      <h2>{data.with}, about {data.title}</h2>
      <p>{data.contact ? `Contact: ${[data.contact.phone, data.contact.email].filter(Boolean).join(', ')}` : 'Contact details appear after a request is accepted.'}</p>
      {data.messages.map((m) => <p key={m.id}><strong>{m.mine ? 'You' : data.with}:</strong> {m.text}</p>)}
      <form onSubmit={send}>
        <input name="text" placeholder="Write a message" maxLength="1000" autoComplete="off" required />
        <button>Send</button>
      </form>
    </article>
  )
}
