import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'

function useSend() {
  const [message, setMessage] = useState('')
  const send = (done, body) => async (e) => {
    e.preventDefault()
    const form = new FormData(e.target)
    for (const [k, v] of Object.entries(body)) form.set(k, v)
    try {
      await api.post(e.target.dataset.url, form)
      setMessage(done)
    } catch (err) {
      setMessage(errorText(err))
    }
  }
  return [message, send]
}

export function Trust({ listing }) {
  const [message, send] = useSend()
  const { data } = useQuery({ queryKey: ['trust', listing.id], queryFn: async () => (await api.get(`/listings/${listing.id}/trust/`)).data, retry: false })
  const loggedIn = Boolean(localStorage.getItem('token'))
  return (
    <>
      {listing.is_hidden && <p role="alert">This listing is hidden while it is reviewed.</p>}
      {data && <p>Seller rating: {data.count ? `${data.rating.toFixed(1)} of 5 (${data.count})` : 'no reviews yet'}. {data.proof === 'approved' && 'Prescription proof verified.'}</p>}
      {listing.is_owner && data?.proof !== 'approved' && (
        <form data-url={`/listings/${listing.id}/trust/`} onSubmit={send('Proof sent for review.', {})}>
          <label>Prescription proof (private, seen by admins only)<input type="file" name="image" accept="image/*" required /></label>
          <button>Upload proof</button>
        </form>
      )}
      {!listing.is_owner && loggedIn && (
        <form data-url="/reports/" onSubmit={send('Report sent.', { listing: listing.id })}>
          <input name="reason" placeholder="What is wrong with this listing?" maxLength="300" required />
          <button>Report listing</button>
        </form>
      )}
      <p role="status">{message}</p>
    </>
  )
}

export function ReviewForm({ kind, id }) {
  const [message, send] = useSend()
  return (
    <form data-url="/reviews/" onSubmit={send('Thanks for your review.', { kind, id })}>
      <label>Rating<select name="rating">{[5, 4, 3, 2, 1].map((n) => <option key={n}>{n}</option>)}</select></label>
      <input name="comment" placeholder="Comment (optional)" maxLength="300" />
      <button>Send review</button>
      <p role="status">{message}</p>
    </form>
  )
}
