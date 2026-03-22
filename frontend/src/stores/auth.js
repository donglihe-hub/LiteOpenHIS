import { defineStore } from 'pinia'
import client from '../api/client'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('litehis_token') || '',
    username: localStorage.getItem('litehis_username') || '',
    roles: JSON.parse(localStorage.getItem('litehis_roles') || '[]')
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    hasRole: (state) => (role) => state.roles.includes(role)
  },
  actions: {
    async login(username, password) {
      const resp = await client.post('/api/v1/auth/login', { username, password })
      this.token = resp.data.access_token
      this.username = resp.data.username
      this.roles = resp.data.roles || []
      localStorage.setItem('litehis_token', this.token)
      localStorage.setItem('litehis_username', this.username)
      localStorage.setItem('litehis_roles', JSON.stringify(this.roles))
    },
    logout() {
      this.token = ''
      this.username = ''
      this.roles = []
      localStorage.removeItem('litehis_token')
      localStorage.removeItem('litehis_username')
      localStorage.removeItem('litehis_roles')
    }
  }
})
