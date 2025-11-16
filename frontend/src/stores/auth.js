import { defineStore } from 'pinia'
import axios from 'axios'

const API_URL = process.env.VUE_APP_API_URL || 'http://localhost:3000/api'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('token') || null,
    isAuthenticated: !!localStorage.getItem('token')
  }),

  getters: {
    currentUser: (state) => state.user,
    isLoggedIn: (state) => state.isAuthenticated
  },

  actions: {
    async login(username, password) {
      try {
        const response = await axios.post(`${API_URL}/auth/login`, {
          username,
          password
        })

        const { token, user } = response.data
        this.token = token
        this.user = user
        this.isAuthenticated = true
        
        localStorage.setItem('token', token)
        
        // 设置axios默认header
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`

        return { success: true }
      } catch (error) {
        console.error('Login error:', error)
        return {
          success: false,
          message: error.response?.data?.error || '登录失败'
        }
      }
    },

    async register(username, email, password) {
      try {
        const response = await axios.post(`${API_URL}/auth/register`, {
          username,
          email,
          password
        })

        const { token, user } = response.data
        this.token = token
        this.user = user
        this.isAuthenticated = true
        
        localStorage.setItem('token', token)
        axios.defaults.headers.common['Authorization'] = `Bearer ${token}`

        return { success: true }
      } catch (error) {
        console.error('Register error:', error)
        return {
          success: false,
          message: error.response?.data?.error || '注册失败'
        }
      }
    },

    async fetchUser() {
      if (!this.token) {
        return
      }

      try {
        const response = await axios.get(`${API_URL}/auth/me`, {
          headers: { Authorization: `Bearer ${this.token}` }
        })
        this.user = response.data
        this.isAuthenticated = true
      } catch (error) {
        console.error('Fetch user error:', error)
        this.logout()
      }
    },

    async changePassword(oldPassword, newPassword) {
      try {
        await axios.put(
          `${API_URL}/auth/password`,
          { oldPassword, newPassword },
          { headers: { Authorization: `Bearer ${this.token}` } }
        )
        return { success: true }
      } catch (error) {
        console.error('Change password error:', error)
        return {
          success: false,
          message: error.response?.data?.error || '修改密码失败'
        }
      }
    },

    logout() {
      this.user = null
      this.token = null
      this.isAuthenticated = false
      localStorage.removeItem('token')
      delete axios.defaults.headers.common['Authorization']
    },

    initAuth() {
      if (this.token) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
        this.fetchUser()
      }
    }
  }
})
