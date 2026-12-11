import { useEffect, useState } from 'react'
import { Link, NavLink, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'
import { useAuth } from './auth'
import Browse from './browse'
import Matches from './matches'
import Requests from './requests'
import { Chat, Inbox, useChats } from './chat'
import Alerts, { useNotifications } from './alerts'
import { AddListing, ListingDetail, MyListings, SAFETY } from './listings'

function Login() {
  const { user, login } = useAuth()
  const [error, setError] = useState('')
  if (user) return <Navigate to="/" />

  const submit = async (e) => {
    e.preventDefault()
    const f = new FormData(e.target)
    try {
      await login(f.get('username'), f.get('password'))
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <form onSubmit={submit}>
      <h2>Log in</h2>
      <input name="username" placeholder="Username" required />
      <input name="password" type="password" placeholder="Password" required />
      <button>Log in</button>
      <p role="alert">{error}</p>
    </form>
  )
}

function Register() {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [coords, setCoords] = useState({})
  const { data: cities = [] } = useQuery({
    queryKey: ['cities'],
    queryFn: async () => (await api.get('/cities/')).data,
  })

  const locate = () =>
    navigator.geolocation.getCurrentPosition(
      ({ coords: c }) => setCoords({ lat: c.latitude.toFixed(6), lng: c.longitude.toFixed(6) }),
      () => setError('Location not shared. Your city is enough.'),
    )

  const submit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/auth/register/', { ...Object.fromEntries(new FormData(e.target)), ...coords })
      navigate('/login')
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <form onSubmit={submit}>
      <h2>Create account</h2>
      <input name="username" placeholder="Username" required />
      <input name="email" type="email" placeholder="Email" required />
      <input name="password" type="password" placeholder="Password (8+ characters)" required />
      <select name="city" required defaultValue="">
        <option value="" disabled>Choose your city</option>
        {cities.map((c) => <option key={c.id} value={c.id}>{c.name}, {c.state}</option>)}
      </select>
      <button type="button" onClick={locate}>{coords.lat ? 'Location added' : 'Use my location (optional)'}</button>
      <button>Create account</button>
      <p role="alert">{error}</p>
    </form>
  )
}

function Profile() {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" />
  return (
    <section>
      <h2>Your profile</h2>
      <p>Username: {user.username}</p>
      <p>Email: {user.email}</p>
      <p>City: {user.city ? `${user.city.name}, ${user.city.state}` : 'Not set'}</p>
      {user.city && (
        <form onSubmit={async (e) => {
          e.preventDefault()
          const form = e.target
          try {
            await api.patch('/auth/me/', { phone: new FormData(form).get('phone') })
            alert('Phone saved.')
            window.location.reload()
          } catch (err) {
            alert(errorText(err))
          }
        }}>
          <label>Phone (shared only after you accept a request)<input name="phone" defaultValue={user.phone} placeholder="10 digits" /></label>
          <button>Save phone</button>
        </form>
      )}
    </section>
  )
}

function Badge({ n }) {
  return n > 0 ? <span className="badge" aria-label={`${n} new`}>{n}</span> : null
}

const Logo = () => (
  <svg viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" aria-hidden="true">
    <circle cx="9" cy="19" r="5.5" /><circle cx="23" cy="19" r="5.5" />
    <path d="M14.5 18.5c1-1 2-1 3 0M3.5 17.5 5 10M28.5 17.5 27 10" />
  </svg>
)

export default function App() {
  const { user, loading, logout } = useAuth()
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  const alerts = useNotifications(Boolean(user)).data?.filter((n) => !n.read).length
  const unread = useChats(Boolean(user)).data?.reduce((n, c) => n + c.unread, 0)
  useEffect(() => setOpen(false), [pathname])
  if (loading) return <main className="center">Loading…</main>

  return (
    <div className="app">
      <header className="site-header">
        <div className="bar">
          <Link to="/" className="brand"><Logo />GlassSwap</Link>
          <button type="button" className="nav-btn menu-toggle" aria-expanded={open} aria-controls="site-nav" onClick={() => setOpen(!open)}>
            {open ? 'Close' : 'Menu'}
          </button>
          <nav id="site-nav" aria-label="Main" className={open ? 'open' : ''}>
            <NavLink to="/" end>Browse</NavLink>
            {user ? (
              <>
                <NavLink to="/matches">My matches</NavLink>
                <NavLink to="/requests">Requests</NavLink>
                <NavLink to="/chat">Messages<Badge n={unread} /></NavLink>
                <NavLink to="/alerts">Alerts<Badge n={alerts} /></NavLink>
                <NavLink to="/mine">My listings</NavLink>
                <NavLink to="/profile">Profile</NavLink>
                <NavLink to="/add" className="cta">Add listing</NavLink>
                <button type="button" className="nav-btn" onClick={logout}>Log out</button>
              </>
            ) : (
              <>
                <NavLink to="/login">Log in</NavLink>
                <NavLink to="/register" className="cta">Register</NavLink>
              </>
            )}
          </nav>
        </div>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Browse />} />
          <Route path="/profile" element={<Profile />} />
          <Route path="/alerts" element={user ? <Alerts /> : <Navigate to="/login" />} />
          <Route path="/chat" element={user ? <Inbox /> : <Navigate to="/login" />} />
          <Route path="/chat/:id" element={user ? <Chat /> : <Navigate to="/login" />} />
          <Route path="/requests" element={user ? <Requests /> : <Navigate to="/login" />} />
          <Route path="/matches" element={user ? <Matches /> : <Navigate to="/login" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/add" element={user ? <AddListing /> : <Navigate to="/login" />} />
          <Route path="/mine" element={user ? <MyListings /> : <Navigate to="/login" />} />
          <Route path="/listings/:id" element={<ListingDetail />} />
        </Routes>
      </main>
      <footer className="site-footer">
        <div>
          <p><strong>Safety note.</strong> {SAFETY}</p>
          <p>GlassSwap: exchange, buy or donate second-hand spectacles, matched by prescription and location.</p>
        </div>
      </footer>
    </div>
  )
}
