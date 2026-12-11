import { createContext, useContext, useEffect, useState } from 'react'
import api from './api'

const AuthContext = createContext(null)
export const useAuth = () => useContext(AuthContext)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const loadUser = async () => setUser((await api.get('/auth/me/')).data)

  const logout = () => {
    localStorage.removeItem('token')
    setUser(null)
  }

  const login = async (username, password) => {
    const { data } = await api.post('/auth/login/', { username, password })
    localStorage.setItem('token', data.access)
    await loadUser()
  }

  useEffect(() => {
    if (!localStorage.getItem('token')) return setLoading(false)
    loadUser().catch(logout).finally(() => setLoading(false))
  }, [])

  return <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>
}
