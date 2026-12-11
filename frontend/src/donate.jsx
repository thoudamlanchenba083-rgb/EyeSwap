import { useQuery } from '@tanstack/react-query'
import api from './api'

const get = (url) => async () => (await api.get(url)).data

export function DonateChoice() {
  const { data } = useQuery({ queryKey: ['partners'], queryFn: get('/donation-partners/') })
  if (!data?.length) return null
  return (
    <label>Donate instead (optional)
      <select name="donate_to">
        <option value="">No, list it on GlassSwap</option>
        {data.map((p) => <option key={p.id} value={p.id}>{p.name}, {p.city} ({p.address})</option>)}
      </select>
    </label>
  )
}

export function ImpactBanner() {
  const { data } = useQuery({ queryKey: ['impact'], queryFn: get('/impact/') })
  if (!data) return null
  return (
    <p>
      <strong>{data.reused} glasses given a second life.</strong> Cities covered: {data.cities}. Donations received: {data.donations}.
    </p>
  )
}
