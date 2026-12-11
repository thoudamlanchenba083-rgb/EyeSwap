import { useState } from 'react'
import { Link, Navigate, Route, Routes, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import api, { errorText } from './api'
import { useAuth } from './auth'
import Browse from './browse'
import Matches from './matches'
import Requests from './requests'
import { Chat, Inbox, useChats } from './chat'
import Alerts, { useNotifications } from './alerts'
import { AddListing, ListingDetail, MyListings } from './listings'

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

export default function App() {
  const { user, loading, logout } = useAuth()
  const alerts = useNotifications(Boolean(user)).data?.filter((n) => !n.read).length
  const unread = useChats(Boolean(user)).data?.reduce((n, c) => n + c.unread, 0)
  if (loading) return <main>Loading…</main>

  return (
    <main>
      <h1>GlassSwap</h1>
      <nav>
        {user ? <><Link to="/">Browse</Link> <Link to="/profile">Profile</Link> <Link to="/matches">My matches</Link> <Link to="/requests">Requests</Link> <Link to="/chat">Messages{user && unread > 0 && ` (${unread})`}</Link> <Link to="/alerts" aria-label="Notifications">🔔{user && alerts > 0 && ` ${alerts}`}</Link> <Link to="/add">Add listing</Link> <Link to="/mine">My listings</Link> <button onClick={logout}>Log out</button></> : <><Link to="/">Browse</Link> <Link to="/login">Log in</Link> <Link to="/register">Register</Link></>}
      </nav>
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
  )
}
