<template>
  <div class="news-detail page">
    <van-nav-bar :title="categoryName || '新闻详情'" left-arrow fixed @click-left="onClickLeft">
      <template #right>
        <van-icon
          v-if="newsDetail"
          :name="isFavorite ? 'star' : 'star-o'"
          class="favorite-icon"
          :class="{ active: isFavorite }"
          size="21"
          @click="toggleFavorite"
        />
      </template>
    </van-nav-bar>

    <div v-if="newsStore.detailLoading && !newsDetail" class="detail-skeleton">
      <div class="skeleton bar lg"></div>
      <div class="skeleton bar lg short"></div>
      <div class="skeleton bar meta"></div>
      <div class="skeleton cover"></div>
      <div class="skeleton bar"></div>
      <div class="skeleton bar"></div>
      <div class="skeleton bar short"></div>
    </div>

    <article v-else-if="newsDetail" class="article anim-fade-up">
      <header class="article-header">
        <span v-if="categoryName" class="kicker">{{ categoryName }}</span>
        <h1 class="title">{{ newsDetail.title }}</h1>
        <div class="meta">
          <span v-if="newsDetail.author">{{ newsDetail.author }}</span>
          <span v-if="newsDetail.publishTime">{{ formatRelativeTime(newsDetail.publishTime) }}</span>
          <span v-if="newsDetail.views != null">{{ formatCount(newsDetail.views) }} 阅读</span>
        </div>
      </header>

      <div v-if="newsDetail.image" class="cover-image">
        <img :src="newsDetail.image" :alt="newsDetail.title" />
      </div>

      <div class="content">
        <p v-for="(paragraph, index) in contentParagraphs" :key="index">
          {{ paragraph }}
        </p>
      </div>

      <section v-if="relatedNews.length" class="related">
        <h2 class="section-title">相关推荐</h2>
        <div class="related-list">
          <div
            v-for="item in relatedNews"
            :key="item.id"
            class="related-item"
            @click="goToRelatedNews(item.id)"
          >
            <div v-if="item.image" class="related-thumb">
              <img :src="item.image" :alt="item.title" loading="lazy" />
            </div>
            <div class="related-title ellipsis-2">{{ item.title }}</div>
          </div>
        </div>
      </section>
    </article>

    <van-empty v-else description="内容不存在或已失效" image-size="80">
      <van-button round size="small" type="primary" @click="onClickLeft">返回</van-button>
    </van-empty>
  </div>
</template>

<script setup>
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { showToast } from 'vant'
import { useNewsStore } from '../store/modules/news'
import { useHistoryStore } from '../store/modules/history'
import { useFavoriteStore } from '../store/modules/favorite'
import { useUserStore } from '../store/user'
import { formatCount, formatRelativeTime } from '../utils/time'

const route = useRoute()
const router = useRouter()
const newsStore = useNewsStore()
const historyStore = useHistoryStore()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()

const newsId = computed(() => Number(route.params.id))
const newsDetail = computed(() => newsStore.newsDetail)
const categoryName = computed(() => {
  const id = newsDetail.value?.categoryId
  if (id == null) return ''
  return newsStore.getCategoryName(id)
})
const relatedNews = computed(() => newsDetail.value?.relatedNews || [])
const contentParagraphs = computed(() =>
  (newsDetail.value?.content || '')
    .split(/\n+/)
    .map((paragraph) => paragraph.trim())
    .filter(Boolean)
)
const isFavorite = computed(() => favoriteStore.isFavorite(newsId.value))

const onClickLeft = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.replace('/home')
  }
}

const goToRelatedNews = (id) => {
  router.push(`/news/detail/${id}`)
}

const loadDetail = async (id) => {
  if (!id) return
  const detail = await newsStore.getNewsDetail(id)
  if (!detail) return

  if (newsStore.categories.length === 0) {
    newsStore.getCategories()
  }

  if (!userStore.getLoginStatus) return

  historyStore.addHistoryApi(id).catch(() => {})

  const result = await favoriteStore.checkFavoriteApi(id)
  if (!result.success) return
  if (result.isFavorite) {
    favoriteStore.addFavorite(detail)
  } else {
    favoriteStore.removeFavorite(id)
  }
}

watch(newsId, (id) => loadDetail(id), { immediate: true })

const toggleFavorite = async () => {
  if (!userStore.getLoginStatus) {
    showToast('请先登录')
    router.push('/login')
    return
  }
  const status = await favoriteStore.toggleFavorite(newsDetail.value)
  if (status === true) {
    showToast('已收藏')
  } else if (status === false) {
    showToast('已取消收藏')
  } else {
    showToast('操作失败，请稍后重试')
  }
}
</script>

<style scoped>
.news-detail {
  padding-bottom: calc(32px + var(--safe-area-inset-bottom));
}

.favorite-icon {
  color: var(--text-color-lighter);
  transition: color 0.2s ease;
}

.favorite-icon.active {
  color: var(--warning-color);
}

.detail-skeleton {
  padding: 24px 20px;
  animation: fade-in 0.3s ease both;
}

.detail-skeleton .bar {
  height: 16px;
  margin-bottom: 12px;
  border-radius: 6px;
}

.detail-skeleton .bar.lg {
  height: 26px;
  width: 92%;
  margin-bottom: 10px;
}

.detail-skeleton .bar.short {
  width: 60%;
}

.detail-skeleton .bar.meta {
  width: 34%;
  height: 12px;
  margin: 16px 0 20px;
}

.detail-skeleton .cover {
  height: 180px;
  margin-bottom: 24px;
  border-radius: 16px;
}

.article {
  padding: 20px 20px 0;
}

.article-header {
  margin-bottom: 18px;
}

.kicker {
  display: inline-block;
  margin-bottom: 10px;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--primary-color);
}

.title {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--text-color);
}

.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 12px;
  font-size: 13px;
  color: var(--text-color-lighter);
}

.cover-image {
  margin-bottom: 20px;
  border-radius: 16px;
  overflow: hidden;
  background-color: var(--fill-color);
}

.cover-image img {
  width: 100%;
}

.content {
  font-size: 17px;
  line-height: 1.75;
  color: var(--text-color);
}

.content p {
  margin: 0 0 18px;
  white-space: pre-wrap;
}

.related {
  margin-top: 12px;
  padding-top: 20px;
  border-top: 1px solid var(--separator);
}

.section-title {
  margin: 0 0 14px;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.related-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.related-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background-color: var(--card-color);
  border-radius: 14px;
  cursor: pointer;
}

.related-item:active {
  transform: scale(0.985);
}

.related-thumb img {
  transition: transform 0.3s ease;
}

.related-item:active .related-thumb img {
  transform: scale(1.04);
}

.related-thumb {
  width: 64px;
  height: 64px;
  flex-shrink: 0;
  border-radius: 10px;
  overflow: hidden;
  background-color: var(--fill-color);
}

.related-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.related-title {
  flex: 1;
  font-size: 15px;
  font-weight: 500;
  line-height: 1.4;
  color: var(--text-color);
}
</style>
