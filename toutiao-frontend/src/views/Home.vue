<template>
  <div class="home">
    <header class="home-header">
      <div class="header-row">
        <h1 class="large-title">{{ $t('home.title') }}</h1>
        <button
          type="button"
          class="header-btn"
          :aria-label="$t('common.allCategories')"
          @click="goToCategory"
        >
          <van-icon name="apps-o" size="18" />
        </button>
      </div>
      <div class="category-scroll">
        <button
          v-for="category in newsStore.categories"
          :key="category.id"
          type="button"
          class="category-pill"
          :class="{ active: category.id === newsStore.currentCategory }"
          @click="selectCategory(category.id)"
        >
          {{ getCategoryTranslation(category.name) }}
        </button>
      </div>
    </header>

    <van-pull-refresh v-model="newsStore.refreshing" @refresh="onRefresh">
      <van-list
        v-model:loading="newsStore.loading"
        :finished="newsStore.finished"
        :finished-text="newsStore.newsList.length ? $t('home.noMore') : ''"
        @load="onLoad"
      >
        <template v-if="showSkeleton">
          <div v-for="n in 4" :key="n" class="skeleton-card card">
            <div class="skeleton-line title skeleton"></div>
            <div class="skeleton-line desc skeleton"></div>
            <div class="skeleton-line meta skeleton"></div>
          </div>
        </template>

        <news-item
          v-for="(item, index) in newsStore.newsList"
          :key="item.id"
          :news="item"
          :index="index % 10"
        />

        <van-empty
          v-if="showEmpty"
          :description="$t('common.notFound')"
          image-size="80"
        >
          <van-button round size="small" type="primary" @click="onRefresh">
            {{ $t('home.refresh') }}
          </van-button>
        </van-empty>
      </van-list>
    </van-pull-refresh>

    <tab-bar />
  </div>
</template>

<script setup>
import { computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useNewsStore } from '../store/modules/news'
import NewsItem from '../components/NewsItem.vue'
import TabBar from '../components/TabBar.vue'

const newsStore = useNewsStore()
const route = useRoute()
const router = useRouter()
const { t } = useI18n()

const categoryKeyMap = {
  '头条': 'headline',
  '社会': 'society',
  '国内': 'domestic',
  '国际': 'international',
  '娱乐': 'entertainment',
  '体育': 'sports',
  '军事': 'military',
  '科技': 'technology',
  '财经': 'finance',
  '更多': 'more'
}

const getCategoryTranslation = (categoryName) => {
  const key = categoryKeyMap[categoryName]
  return key ? t(`home.categories.${key}`) : categoryName
}

const showSkeleton = computed(
  () =>
    !newsStore.newsList.length &&
    (newsStore.categoriesLoading ||
      newsStore.loading ||
      !newsStore.categoriesLoaded)
)

const showEmpty = computed(
  () =>
    newsStore.categoriesLoaded &&
    !newsStore.loading &&
    !newsStore.categoriesLoading &&
    !newsStore.newsList.length &&
    (newsStore.finished || !newsStore.currentCategory)
)

const selectCategory = async (categoryId) => {
  if (categoryId === newsStore.currentCategory) return
  await newsStore.changeCategory(categoryId)
  router.replace({ path: '/home', query: { categoryId } })
}

const init = async () => {
  await newsStore.getCategories()
  const queryId = Number(route.query.categoryId)
  const target =
    newsStore.categories.find((category) => category.id === queryId) ||
    newsStore.categories[0]
  if (!target) return
  if (!newsStore.newsList.length || newsStore.currentCategory !== target.id) {
    await newsStore.changeCategory(target.id)
  }
}

onMounted(init)

watch(
  () => route.query.categoryId,
  async (value) => {
    const categoryId = Number(value)
    if (!categoryId || categoryId === newsStore.currentCategory) return
    if (!newsStore.categories.some((category) => category.id === categoryId)) return
    await newsStore.changeCategory(categoryId)
  }
)

const goToCategory = () => {
  router.push('/category')
}

const onRefresh = async () => {
  if (!newsStore.categories.length || !newsStore.currentCategory) {
    newsStore.refreshing = false
    await init()
    return
  }
  newsStore.getNewsList(true)
}

const onLoad = () => {
  newsStore.getNewsList()
}
</script>

<style scoped>
.home {
  min-height: 100vh;
  padding-bottom: calc(66px + var(--safe-area-inset-bottom));
  background-color: var(--background-color);
}

.home-header {
  position: sticky;
  top: 0;
  z-index: 30;
  padding: calc(14px + env(safe-area-inset-top)) 16px 8px;
  background: var(--nav-bg);
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  animation: fade-in 0.3s ease both;
}

.header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.header-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  padding: 0;
  border: none;
  border-radius: 50%;
  background: var(--fill-color);
  color: var(--text-color);
  cursor: pointer;
}

.category-scroll {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  padding-bottom: 2px;
  overflow-x: auto;
  scrollbar-width: none;
}

.category-scroll::-webkit-scrollbar {
  display: none;
}

.category-pill {
  flex-shrink: 0;
  padding: 7px 14px;
  border: none;
  border-radius: 980px;
  background: var(--fill-color);
  color: var(--text-color);
  font-size: 14px;
  font-weight: 500;
  line-height: 1.3;
  cursor: pointer;
  transition: background-color 0.2s ease, color 0.2s ease;
}

.category-pill.active {
  background: var(--primary-color);
  color: #fff;
}

.skeleton-card {
  margin: 12px 16px 12px;
  padding: 16px;
  animation: fade-in 0.3s ease both;
}

.skeleton-line {
  height: 16px;
  margin-bottom: 10px;
  border-radius: 6px;
}

.skeleton-line.title {
  width: 70%;
  height: 18px;
}

.skeleton-line.desc {
  width: 100%;
}

.skeleton-line.meta {
  width: 40%;
  height: 12px;
  margin-bottom: 0;
}
</style>
