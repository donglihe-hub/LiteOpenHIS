import axios from 'axios'

const client = axios.create({
  baseURL: '/',
  timeout: 10000
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('litehis_token')
  config.headers = config.headers || {}
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error?.response?.status
    const reqUrl = error?.config?.url || ''
    if (status === 401 && !reqUrl.includes('/api/v1/auth/login')) {
      localStorage.removeItem('litehis_token')
      localStorage.removeItem('litehis_username')
      localStorage.removeItem('litehis_roles')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default client
