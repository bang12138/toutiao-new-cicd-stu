<template>
  <div class="page category-page">
    <van-nav-bar
      :title="$t('common.allCategories')"
      left-arrow
      fixed
      @click-left="onClickLeft"
    />

    <div v-if="categories.length" class="category-grid">
      <button
        v-for="(category, index) in categories"
        :key="category.id"
        type="button"
        class="category-card anim-fade-up"
        :style="{ animationDelay: `${index * 45}ms` }"
        @click="goToCategoryNews(category.id)"
      >
        <span class="category-icon">
          <van-icon name="newspaper-o" size="20" />
        </span>
        <span class="category-name">{{ getCategoryTranslation(category.name) }}</span>
      </button>
    </div>

    <van-empty v-else-if="!newsStore.categoriesLoading" description="暂无分类" image-size="80" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useNewsStore } from '../store/modules/news'

const router = useRouter()
const { t } = useI18n()
const newsStore = useNewsStore()

const categories = computed(() => newsStore.categories)

onMounted(() => {
  if (!newsStore.categories.length) {
    newsStore.getCategories()
  }
})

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

const onClickLeft = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.replace('/home')
  }
}

const goToCategoryNews = (categoryId) => {
  router.push({ path: '/home', query: { categoryId } })
}
</script>

<style scoped>
.category-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  padding: 16px;
}

.category-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px 8px;
  border: none;
  border-radius: 16px;
  background-color: var(--card-color);
  cursor: pointer;
  transition: transform 0.15s ease;
}

.category-card:active {
  transform: scale(0.96);
}

.category-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background-color: var(--fill-color);
  color: var(--primary-color);
}

.category-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-color);
}
</style>
