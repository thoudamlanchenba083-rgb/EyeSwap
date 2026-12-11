import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  const isPublic = ['/auth/login/', '/auth/register/', '/cities/'].includes(config.url)
  if (token && !isPublic) config.headers.Authorization = `Bearer ${token}`
  return config
})

export const errorText = (err) =>
  err.response?.status < 500
    ? Object.values(err.response.data).flat().join(' ')
    : 'Something went wrong. Check that Django is running.'

export default api
