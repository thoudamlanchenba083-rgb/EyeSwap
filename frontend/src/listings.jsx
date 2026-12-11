import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'
import { RequestBox } from './requests'
import { MessageSeller } from './chat'
import { Trust } from './trust'
import { Wish } from './alerts'
import { DonateChoice } from './donate'

const get = (url) => async () => (await api.get(url)).data
const label = (v) => v.replaceAll('_', ' ')
export const SAFETY = 'Please confirm with an optometrist before using second-hand glasses. A wrong prescription can cause headaches and eye strain.'

const Select = ({ name, options }) => (
  <label>{label(name)}
    <select name={name}>{options.map((o) => <option key={o} value={o}>{label(o)}</option>)}</select>
  </label>
)

export const Eye = ({ side }) => (
  <fieldset>
    <legend>{side} eye</legend>
    <input name={`${side}_sph`} type="number" step="0.25" min="-20" max="20" placeholder="SPH" required />
    <input name={`${side}_cyl`} type="number" step="0.25" min="-6" max="0" placeholder="CYL (blank if none)" />
    <input name={`${side}_axis`} type="number" min="0" max="180" placeholder="AXIS (needed with CYL)" />
    <input name={`${side}_add`} type="number" step="0.25" min="0.25" max="4" placeholder="ADD (bifocal/progressive)" />
  </fieldset>
)

export function AddListing() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    const form = new FormData(e.target)
    for (const side of ['right', 'left']) {
      const eye = {}
      for (const key of ['sph', 'cyl', 'axis', 'add']) {
        eye[key] = form.get(`${side}_${key}`)
        form.delete(`${side}_${key}`)
      }
      form.set(side, JSON.stringify(eye))
    }
    if (!form.get('donate_to')) form.delete('donate_to')
    else form.set('listing_type', 'free')
    if (!form.get('pd')) form.delete('pd')
    if (!form.get('price')) form.delete('price')
    setBusy(true)
    try {
      const { data } = await api.post('/listings/', form)
      navigate(`/listings/${data.id}`)
    } catch (err) {
      setError(errorText(err))
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <h2>Add listing</h2>
      <input name="title" placeholder="Title" maxLength="100" required />
      <textarea name="description" placeholder="Description (optional)" maxLength="1000" />
      <Select name="listing_type" options={['sell', 'exchange', 'free']} />
      <input name="price" type="number" min="1" placeholder="Price in Rs (only if selling)" />
      <Select name="frame_type" options={['full_rim', 'half_rim', 'rimless']} />
      <Select name="lens_type" options={['single_vision', 'bifocal', 'progressive']} />
      <Select name="condition" options={['like_new', 'good', 'fair']} />
      <Eye side="right" />
      <Eye side="left" />
      <input name="pd" type="number" step="0.5" min="45" max="80" placeholder="PD (optional)" />
      <label>Photos (1 to 5)<input name="photos" type="file" accept="image/jpeg,image/png,image/webp" multiple required /></label>
      <DonateChoice />
      <button disabled={busy}>Post listing</button>
      <p role="alert">{error}</p>
    </form>
  )
}

export function MyListings() {
  const { data, isPending, isError } = useQuery({ queryKey: ['mine'], queryFn: get('/listings/mine/'), gcTime: 0 })
  if (isPending) return <p>Loading…</p>
  if (isError) return <p>Could not load your listings.</p>
  return (
    <section>
      <h2>My listings</h2>
      {!data.length && <p>No listings yet. <Link to="/add">Add your first pair.</Link></p>}
      <ul>{data.map((l) => <li key={l.id}><Link to={`/listings/${l.id}`}>{l.title}</Link> ({l.status})</li>)}</ul>
    </section>
  )
}

export function ListingDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { data: l, isPending, isError, refetch } = useQuery({ queryKey: ['listing', id], queryFn: get(`/listings/${id}/`) })
  if (isPending) return <p>Loading…</p>
  if (isError) return <p>Listing not found.</p>

  const mark = async (status) => {
    await api.patch(`/listings/${id}/`, { status })
    refetch()
  }
  const remove = async () => {
    await api.delete(`/listings/${id}/`)
    navigate('/mine')
  }

  return (
    <article>
      <h2>{l.title}</h2>
      {l.images.map((src) => <img key={src} src={src} alt={l.title} />)}
      <p>{l.listing_type === 'sell' ? `Rs ${l.price}` : label(l.listing_type)}, {l.city_name}, {l.status}</p>
      <p>{label(l.frame_type)}, {label(l.lens_type)}, {label(l.condition)}{l.pd && `, PD ${l.pd}`}</p>
      <table>
        <thead><tr><th>Eye</th><th>SPH</th><th>CYL</th><th>AXIS</th><th>ADD</th></tr></thead>
        <tbody>{l.prescriptions.map((p) => <tr key={p.eye}><td>{p.eye}</td><td>{p.sph}</td><td>{p.cyl}</td><td>{p.axis ?? '-'}</td><td>{p.add ?? '-'}</td></tr>)}</tbody>
      </table>
      <p>{l.description}</p>
      <p><strong>{SAFETY}</strong></p>
      <RequestBox listing={l} />
      {!l.is_owner && <Wish listing={l.id} />}
      <Trust listing={l} />
      {!l.is_owner && localStorage.getItem('token') && <MessageSeller listing={l.id} />}
      {l.is_owner && (
        <p>
          {l.status === 'available' && <><button onClick={() => mark('sold')}>Mark sold</button> <button onClick={() => mark('exchanged')}>Mark exchanged</button> </>}
          <button onClick={remove}>Delete listing</button>
        </p>
      )}
    </article>
  )
}
