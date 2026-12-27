import { defineStore } from 'pinia'
import axios from 'axios'
import { apiConfig } from '../../config/api'

const PAGE_SIZE = 10

const normalizeNews = (item = {}) => ({
  ...item,
  description: item.description || '',
  image: item.image || '',
  author: item.author || '',
  publishTime: item.publishTime || item.publish_time || item.created_at || '',
  categoryId: item.categoryId ?? item.category_id ?? null
})

export const useNewsStore = defineStore('news', {
  state: () => ({
    categories: [],
    currentCategory: null,
    newsList: [],
    page: 1,
    total: 0,
    hasMore: true,
    loading: false,
    refreshing: false,
    finished: false,
    categoriesLoading: false,
    categoriesLoaded: false,
    detailLoading: false,
    newsDetail: null
  }),

  getters: {
    getCategoryName: (state) => (id) =>
      state.categories.find((category) => category.id === id)?.name || ''
  },

  actions: {
    async getCategories() {
      if (this.categoriesLoading || this.categories.length) return this.categories
      this.categoriesLoading = true
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/news/categories`)
        if (data?.code === 200) {
          this.categories = [...(data.data || [])].sort(
            (a, b) => (a.sort_order ?? 0) - (b.sort_order ?? 0)
          )
          if (!this.currentCategory && this.categories.length) {
            this.currentCategory = this.categories[0].id
          }
        }
      } catch (error) {
        console.error('获取新闻分类失败:', error)
      } finally {
        this.categoriesLoading = false
        this.categoriesLoaded = true
      }
      return this.categories
    },

    async changeCategory(categoryId) {
      if (categoryId == null) return
      this.currentCategory = categoryId
      this.newsList = []
      this.page = 1
      this.total = 0
      this.hasMore = true
      this.finished = false
      await this.getNewsList(true)
    },

    async getNewsList(refresh = false) {
      if (!this.currentCategory) {
        this.loading = false
        return
      }
      if (!refresh && this.finished) return

      if (refresh) {
        this.refreshing = true
        this.loading = true
        this.newsList = []
        this.page = 1
        this.total = 0
        this.hasMore = true
        this.finished = false
      } else {
        this.loading = true
      }

      const requestPage = this.page
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/news/list`, {
          params: {
            categoryId: this.currentCategory,
            page: requestPage,
            // 后端 /api/news/list 的查询参数名是 pagesize（小写）
            pagesize: PAGE_SIZE
          }
        })
        if (data?.code === 200) {
          const payload = data.data || {}
          const list = (payload.list || []).map(normalizeNews)
          this.newsList = refresh ? list : [...this.newsList, ...list]
          this.total = payload.total ?? this.newsList.length
          this.hasMore = payload.hasMore ?? this.newsList.length < this.total
          this.page = requestPage + 1
          if (!this.hasMore || list.length < PAGE_SIZE) {
            this.finished = true
          }
        }
      } catch (error) {
        console.error('获取新闻列表失败:', error)
        this.finished = true
      } finally {
        this.loading = false
        this.refreshing = false
      }
    },

    async getNewsDetail(id) {
      this.detailLoading = true
      this.newsDetail = null
      try {
        const { data } = await axios.get(`${apiConfig.baseURL}/api/news/detail`, {
          params: { id }
        })
        if (data?.code === 200) {
          this.newsDetail = normalizeNews(data.data || {})
          return this.newsDetail
        }
      } catch (error) {
        console.error('获取新闻详情失败:', error)
      } finally {
        this.detailLoading = false
      }
      return null
    }
  }
})
