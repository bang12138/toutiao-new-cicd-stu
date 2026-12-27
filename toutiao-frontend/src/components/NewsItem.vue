<template>
  <article class="news-card" :style="enterStyle" @click="goToDetail">
    <div class="news-main">
      <h3 class="news-title ellipsis-2">{{ news.title }}</h3>
      <p v-if="news.description" class="news-desc ellipsis-2">{{ news.description }}</p>
      <div class="news-meta">
        <span v-if="news.author">{{ news.author }}</span>
        <span v-if="relativeTime">{{ relativeTime }}</span>
        <span v-if="news.views != null" class="views">
          <van-icon name="eye-o" />
          {{ viewsText }}
        </span>
      </div>
    </div>
    <div v-if="news.image" class="news-thumb">
      <img :src="news.image" :alt="news.title" loading="lazy" />
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { formatCount, formatRelativeTime } from '../utils/time'

const props = defineProps({
  news: {
    type: Object,
    required: true
  },
  index: {
    type: Number,
    default: 0
  }
})

const router = useRouter()

const enterStyle = computed(() => ({
  animationDelay: `${Math.min(props.index, 8) * 45}ms`
}))

const relativeTime = computed(() => formatRelativeTime(props.news.publishTime))
const viewsText = computed(() => `${formatCount(props.news.views)} 阅读`)

const goToDetail = () => {
  router.push(`/news/detail/${props.news.id}`)
}
</script>

<style scoped>
.news-card {
  display: flex;
  gap: 12px;
  margin: 0 16px 12px;
  padding: 16px;
  background-color: var(--card-color);
  border-radius: 16px;
  cursor: pointer;
  animation: fade-up 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.news-card:active {
  transform: scale(0.985);
}

.news-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.news-title {
  margin: 0;
  font-size: 17px;
  font-weight: 600;
  line-height: 1.35;
  letter-spacing: -0.01em;
  color: var(--text-color);
}

.news-desc {
  margin: 6px 0 0;
  font-size: 14px;
  line-height: 1.45;
  color: var(--text-color-light);
}

.news-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: auto;
  padding-top: 10px;
  font-size: 12px;
  color: var(--text-color-lighter);
}

.views {
  display: inline-flex;
  align-items: center;
  gap: 3px;
}

.news-thumb {
  width: 102px;
  height: 78px;
  flex-shrink: 0;
  border-radius: 12px;
  overflow: hidden;
  background-color: var(--fill-color);
}

.news-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
</style>
