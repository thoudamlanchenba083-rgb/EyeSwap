import { Link, useSearchParams } from 'react-router-dom'
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'

import { SaveSearch } from './alerts'
import { ImpactBanner } from './donate'

const label = (v) => v.replaceAll('_', ' ')

const Pick = ({ name, title, options, value, any = true }) => (
  <label>{title}
    <select name={name} defaultValue={value}>
      {any && <option value="">Any</option>}
      {options.map(([v, text]) => <option key={v} value={v}>{text}</option>)}
    </select>
  </label>
)
const plain = (...values) => values.map((v) => [v, label(v)])

export default function Browse() {
  const [params, setParams] = useSearchParams()
  const value = (name) => params.get(name) ?? ''
  const page = Number(params.get('page') || 1)
  const cities = useQuery({ queryKey: ['cities'], queryFn: async () => (await api.get('/cities/')).data })
  const list = useQuery({
    queryKey: ['browse', params.toString()],
    queryFn: async () => (await api.get('/listings/', { params })).data,
    placeholderData: keepPreviousData,
    retry: false,
  })

  const apply = (e) => {
    e.preventDefault()
    setParams([...new FormData(e.target)].filter(([, v]) => v !== ''))
  }
  const go = (n) => setParams({ ...Object.fromEntries(params), page: n })
  const number = (name, title, step) => (
    <label>{title}<input name={name} type="number" step={step} defaultValue={value(name)} /></label>
  )

  return (
    <div className="browse">
      <form key={`${params}-${cities.data?.length}`} onSubmit={apply}>
        {number('sph_min', 'SPH from', '0.25')}
        {number('sph_max', 'SPH to', '0.25')}
        {number('cyl_min', 'CYL from', '0.25')}
        {number('cyl_max', 'CYL to', '0.25')}
        {number('price_min', 'Price from (Rs)', '1')}
        {number('price_max', 'Price to (Rs)', '1')}
        <Pick name="city" title="City" value={value('city')} options={(cities.data ?? []).map((c) => [c.id, c.name])} />
        <Pick name="listing_type" title="Type" value={value('listing_type')} options={plain('sell', 'exchange', 'free')} />
        <Pick name="frame_type" title="Frame" value={value('frame_type')} options={plain('full_rim', 'half_rim', 'rimless')} />
        <Pick name="condition" title="Condition" value={value('condition')} options={plain('like_new', 'good', 'fair')} />
        <Pick name="sort" title="Sort by" any={false} value={value('sort')} options={plain('newest', 'price', 'nearest')} />
        <button>Apply filters</button>
        <button type="button" onClick={() => setParams({})}>Clear</button>
      </form>
      <section>
        <ImpactBanner />
        <h2>Browse glasses</h2>
        <SaveSearch />
        {list.isPending && <p>Loading…</p>}
        {list.isError && <p role="alert">{errorText(list.error)}</p>}
        {list.data && !list.data.results.length && <p>No glasses match these filters. Try a wider range or another city.</p>}
        <div className="grid">
          {list.data?.results.map((l) => (
            <Link key={l.id} to={`/listings/${l.id}`} className="card">
              <img src={l.images[0]} alt="" />
              <strong>{l.title}</strong>
              <span>{l.listing_type === 'sell' ? `Rs ${l.price}` : label(l.listing_type)}, {l.city_name}</span>
              <span>{l.prescriptions.map((p) => `${p.eye} ${p.sph}`).sort().reverse().join(' / ')}</span>
            </Link>
          ))}
        </div>
        {list.data && (list.data.previous || list.data.next) && (
          <p>
            <button disabled={!list.data.previous} onClick={() => go(page - 1)}>Previous</button>{' '}
            <button disabled={!list.data.next} onClick={() => go(page + 1)}>Next</button>
          </p>
        )}
      </section>
    </div>
  )
}
