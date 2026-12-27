import { defineStore } from 'pinia'
import axios from 'axios'
import { useUserStore } from '../user'
import { apiConfig } from '../../config/api'

const PAGE_SIZE = 10

const normalizeFavorite = (item = {}) => ({
  ...item,
  description: item.description || '',
  image: item.image || '',
  author: item.author || '',
  publishTime: item.publishTime || item.publish_time || '',
  favoriteTime: item.favoriteTime || item.favorite_time || ''
})

const failure = (error, fallback) => ({
  success: false,
  message: error?.response?.data?.message || fallback
})

export const useFavoriteStore = defineStore('favorite', {
  state: () => ({
    favorites: [],
    page: 1,
    total: 0,
    hasMore: false,
    loading: false
  }),

  getters: {
    getFavorites: (state) => state.favorites,
    isFavorite: (state) => (id) =>
      state.favorites.some((item) => Number(item.id) === Number(id))
  },

  actions: {
    async checkFavoriteApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        return { success: true, isFavorite: false, isLocal: true }
      }
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/favorite/check`, {
          params: { newsId },
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) {
          return { success: true, isFavorite: Boolean(data.data?.isFavorite) }
        }
        return { success: false, message: data?.message || '获取收藏状态失败' }
      } catch (error) {
        console.error('检查收藏状态失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    async addFavoriteApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.post(
          `${apiConfig.baseURL}/api/favorite/add`,
          { newsId },
          { headers: { Authorization: userStore.token } }
        )
        if (data?.code === 200) return { success: true, data: data.data }
        return { success: false, message: data?.message || '收藏失败' }
      } catch (error) {
        console.error('添加收藏失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    async removeFavoriteApi(newsId) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.delete(`${apiConfig.baseURL}/api/favorite/remove`, {
          params: { newsId },
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) return { success: true }
        return { success: false, message: data?.message || '取消收藏失败' }
      } catch (error) {
        console.error('取消收藏失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    async getFavoriteListApi(page = 1, pageSize = PAGE_SIZE) {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) {
        return { success: false, message: '请先登录', needLogin: true }
      }
      this.loading = true
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/favorite/list`, {
          params: { page, pageSize },
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) {
          const payload = data.data || {}
          const list = (payload.list || []).map(normalizeFavorite)
          this.favorites = page === 1 ? list : [...this.favorites, ...list]
          this.page = page
          this.total = payload.total ?? this.favorites.length
          this.hasMore = payload.hasMore ?? this.favorites.length < this.total
          return { success: true, data: payload }
        }
        return { success: false, message: data?.message || '获取收藏列表失败' }
      } catch (error) {
        console.error('获取收藏列表失败:', error)
        return failure(error, '网络异常，请稍后再试')
      } finally {
        this.loading = false
      }
    },

    async clearFavoritesApi() {
      const userStore = useUserStore()
      if (!userStore.getLoginStatus) return { success: false, message: '请先登录' }
      try {
        const { data } = await axios.delete(`${apiConfig.baseURL}/api/favorite/clear`, {
          headers: { Authorization: userStore.token }
        })
        if (data?.code === 200) return { success: true, message: data.message }
        return { success: false, message: data?.message || '清空收藏失败' }
      } catch (error) {
        console.error('清空收藏失败:', error)
        return failure(error, '网络异常，请稍后再试')
      }
    },

    addFavorite(news) {
      if (!news?.id || this.isFavorite(news.id)) return
      this.favorites.unshift({
        ...news,
        favoriteTime: news.favoriteTime || new Date().toISOString()
      })
      this.total += 1
    },

    removeFavorite(id) {
      const before = this.favorites.length
      this.favorites = this.favorites.filter((item) => Number(item.id) !== Number(id))
      if (this.favorites.length !== before) {
        this.total = Math.max(0, this.total - 1)
      }
    },

    async toggleFavorite(news) {
      if (!news?.id) return null
      if (this.isFavorite(news.id)) {
        const result = await this.removeFavoriteApi(news.id)
        if (!result.success) return null
        this.removeFavorite(news.id)
        return false
      }
      const result = await this.addFavoriteApi(news.id)
      if (!result.success) return null
      this.addFavorite(news)
      return true
    }
  }
})
