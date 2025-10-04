import { defineStore } from 'pinia'
import api from '../api/axios'
import { jwtDecode } from 'jwt-decode'
import router from '../router' // make sure you have this import

export const useAuthStore = defineStore('auth', {
  state: () => ({
    accessToken: localStorage.getItem('access_token') || null,
    refreshToken: localStorage.getItem('refresh_token') || null,
    user: null,
  }),
  getters: {
    isAuthenticated: (state) => !!state.accessToken,
  },
  actions: {
    async login(username, password) {
      try {
        const response = await api.post('/auth/jwt/create/', {
          username,
          password,
        })

        this.accessToken = response.data.access
        this.refreshToken = response.data.refresh

        localStorage.setItem('access_token', this.accessToken)
        localStorage.setItem('refresh_token', this.refreshToken)

        this.user = jwtDecode(this.accessToken)

        this.startTokenWatcher() // start expiry watcher
      } catch (error) {
        throw error
      }
    },

    async logout() {
      try {
        if (this.refreshToken) {
          await api.post('/auth/jwt/blacklist/', {
            refresh: this.refreshToken,
          })
        }
      } catch (err) {
        console.error('Error blacklisting token:', err)
      } finally {
        this.clearAuth()
        router.push('/login')
      }
    },

    clearAuth() {
      this.accessToken = null
      this.refreshToken = null
      this.user = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    },

    checkTokenOnLoad() {
      if (this.accessToken) {
        try {
          const decoded = jwtDecode(this.accessToken)
          const now = Date.now() / 1000

          if (decoded.exp && decoded.exp < now) {
            // Token expired
            this.logout()
          } else {
            this.user = decoded
            this.startTokenWatcher()
          }
        } catch (err) {
          console.error('Invalid token:', err)
          this.logout()
        }
      } else {
        router.push('/login')
      }
    },

    startTokenWatcher() {
      if (!this.accessToken) return
      const decoded = jwtDecode(this.accessToken)
      const now = Date.now() / 1000
      const expiresIn = (decoded.exp - now) * 1000

      setTimeout(() => {
        this.logout()
      }, expiresIn)
    },
  },
})
