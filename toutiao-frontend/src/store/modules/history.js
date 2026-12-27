import { defineStore } from 'pinia'
import axios from 'axios'
import { useUserStore } from '../user'
import { apiConfig } from '../../config/api'

const PAGE_SIZE = 10

const normalizeHistory = (item = {}) => ({
  ...item,
  description: item.description || '',
  image: item.image || '',
  author: item.author || '',
  publishTime: item.publishTime || item.publish_time || '',
  viewTime: item.viewTime || item.view_time || ''
})

const failure = (error, fallback) => ({
  success: false,
  message: error?.response?.data?.message || fallback
})

export const useHistoryStore = defineStore('history', {
  state: () => ({
    history: [],
    page: 1,
    total: 0,
    hasMore: false,
    loading: false
  }),

  getters: {
    getHistory: (state) => state.history
  },

  actions: {
    async addHistoryApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.post(
          `${apiConfig.baseURL}/api/history/add`,
          { newsId },
          { headers: { Authorization: userStore.token } }
        )
        if (data?.code === 200) return { success: true, data: data.data }
        return { success: false, message: data?.message || '添加浏览记录失败' }
      } catch (error) {
        console.error('添加浏览记录失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    async getHistoryListApi(page = 1, pageSize = PAGE_SIZE) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        return { success: false, message: '请先登录', needLogin: true }
      }
      this.loading = true
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/history/list`, {
          params: { page, pageSize },
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) {
          const payload = data.data || {}
          const list = (payload.list || []).map(normalizeHistory)
          this.history = page === 1 ? list : [...this.history, ...list]
          this.page = page
          this.total = payload.total ?? this.history.length
          this.hasMore = payload.hasMore ?? this.history.length < this.total
          return { success: true, data: payload }
        }
        return { success: false, message: data?.message || '获取浏览历史失败' }
      } catch (error) {
        console.error('获取浏览历史失败:', error)
        return failure(error, '网络异常，请稍后再试')
      } finally {
        this.loading = false
      }
    },

    async removeHistoryApi(historyId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.delete(
          `${apiConfig.baseURL}/api/history/delete/${historyId}`,
          { headers: { Authorization: userStore.token } }
        )
        if (data?.code === 200) {
          this.removeHistory(historyId)
          return { success: true }
        }
        return { success: false, message: data?.message || '删除浏览记录失败' }
      } catch (error) {
        console.error('删除浏览记录失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    async clearHistoryApi() {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.delete(`${apiConfig.baseURL}/api/history/clear`, {
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) {
          this.history = []
          this.total = 0
          this.hasMore = false
          return { success: true }
        }
        return { success: false, message: data?.message || '清空浏览历史失败' }
      } catch (error) {
        console.error('清空浏览历史失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    removeHistory(historyId) {
      const before = this.history.length
      this.history = this.history.filter((item) => Number(item.id) !== Number(historyId))
      if (this.history.length !== before) {
        this.total = Math.max(0, this.total - 1)
      }
    }
  }
})
