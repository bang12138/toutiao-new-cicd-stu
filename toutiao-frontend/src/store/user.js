import { defineStore } from 'pinia'
import axios from 'axios'
import { apiConfig } from '../config/api'

const getErrorMessage = (error, fallback) =>
  error?.response?.data?.message || error?.response?.data?.detail || fallback

export const useUserStore = defineStore('user', {
  state: () => ({
    userInfo: null,
    token: '',
    isLogin: false
  }),

  getters: {
    getUserInfo: (state) => state.userInfo,
    getToken: (state) => state.token,
    getLoginStatus: (state) => state.isLogin,
    getUserBio: (state) => state.userInfo?.bio || '',
    getDisplayName: (state) => state.userInfo?.nickname || state.userInfo?.username || ''
  },

  actions: {
    authHeader() {
      return { headers: { Authorization: this.token } }
    },

    async login(userData) {
      try {
        const { data } = await axios.post(`${apiConfig.baseURL}/api/user/login`, {
          username: userData.username,
          password: userData.password
        })
        if (data?.code === 200) {
          this.userInfo = data.data.userInfo
          this.token = data.data.token
          this.isLogin = true
          return { success: true, message: data.message || '登录成功' }
        }
        return { success: false, message: data?.message || '登录失败' }
      } catch (error) {
        console.error('登录请求失败:', error)
        return { success: false, message: getErrorMessage(error, '登录失败，请稍后再试') }
      }
    },

    async register(userData) {
      try {
        const { data } = await axios.post(`${apiConfig.baseURL}/api/user/register`, {
          username: userData.username,
          password: userData.password
        })
        if (data?.code === 200) {
          this.userInfo = data.data.userInfo
          this.token = data.data.token
          this.isLogin = true
          return { success: true, message: data.message || '注册成功' }
        }
        return { success: false, message: data?.message || '注册失败' }
      } catch (error) {
        console.error('注册请求失败:', error)
        return { success: false, message: getErrorMessage(error, '注册失败，请稍后再试') }
      }
    },

    logout() {
      this.userInfo = null
      this.token = ''
      this.isLogin = false
    },

    async getUserInfoDetail() {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/user/info`, this.authHeader())
        if (data?.code === 200) {
          this.userInfo = data.data
          return { success: true, data: data.data }
        }
        return { success: false, message: data?.message || '获取用户信息失败' }
      } catch (error) {
        console.error('获取用户信息失败:', error)
        return { success: false, message: getErrorMessage(error, '获取用户信息失败，请稍后再试') }
      }
    },

    async updateUserInfo(payload) {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const { data } = await axios.put(
          `${apiConfig.baseURL}/api/user/update`,
          payload,
          this.authHeader()
        )
        if (data?.code === 200) {
          this.userInfo = { ...(this.userInfo || {}), ...(data.data || payload) }
          return { success: true, message: data.message || '更新成功' }
        }
        return { success: false, message: data?.message || '更新失败' }
      } catch (error) {
        console.error('更新用户信息失败:', error)
        return { success: false, message: getErrorMessage(error, '更新失败，请稍后再试') }
      }
    },

    updateUserBio(bio) {
      return this.updateUserInfo({ bio })
    },

    async updatePassword(oldPassword, newPassword) {
      if (!this.token) return { success: false, message: '未登录' }
      try {
        const { data } = await axios.put(
          `${apiConfig.baseURL}/api/user/password`,
          { oldPassword, newPassword },
          this.authHeader()
        )
        if (data?.code === 200) {
          return { success: true, message: data.message || '密码修改成功' }
        }
        return { success: false, message: data?.message || '密码修改失败' }
      } catch (error) {
        console.error('修改密码失败:', error)
        return { success: false, message: getErrorMessage(error, '密码修改失败，请稍后再试') }
      }
    }
  },

  persist: {
    key: 'user-store'
  }
})
