<template>
  <div class="page favorite-page">
    <van-nav-bar title="我的收藏" left-arrow fixed @click-left="onClickLeft">
      <template #right>
        <span v-if="isLogin && favorites.length" class="nav-action" @click="onClickClear">清空</span>
      </template>
    </van-nav-bar>

    <div v-if="!firstLoaded && isLogin" class="loading-wrap">
      <p class="loading-text">加载中...</p>
    </div>

    <div v-else-if="favorites.length" class="list">
      <div
        v-for="(item, index) in favorites"
        :key="item.id"
        class="item card anim-fade-up"
        :style="{ animationDelay: `${Math.min(index, 8) * 45}ms` }"
        @click="goToNewsDetail(item.id)"
      >
        <div v-if="item.image" class="thumb">
          <img :src="item.image" :alt="item.title" loading="lazy" />
        </div>
        <div v-else class="thumb thumb-placeholder">
          <van-icon name="newspaper-o" size="22" />
        </div>
        <div class="info">
          <div class="title ellipsis-2">{{ item.title }}</div>
          <div class="meta">
            <span v-if="item.author">{{ item.author }}</span>
            <span v-if="item.favoriteTime">收藏于 {{ formatRelativeTime(item.favoriteTime) }}</span>
          </div>
        </div>
        <button
          type="button"
          class="remove-btn"
          aria-label="取消收藏"
          @click.stop="confirmDelete(item)"
        >
          <van-icon name="cross" size="12" />
        </button>
      </div>
      <div class="list-footer">
        <van-button
          v-if="favoriteStore.hasMore"
          round
          plain
          size="small"
          :loading="loadingMore"
          @click="loadMore"
        >
          加载更多
        </van-button>
        <span v-else class="footer-text">共 {{ favoriteStore.total || favorites.length }} 条收藏</span>
      </div>
    </div>

    <div v-else-if="!isLogin" class="empty-wrap">
      <van-empty :description="$t('my.notLoggedIn')" image-size="80">
        <van-button round type="primary" size="small" @click="goToLogin">
          {{ $t('my.goToLogin') }}
        </van-button>
      </van-empty>
    </div>

    <div v-else class="empty-wrap">
      <van-empty description="暂无收藏内容" image-size="80">
        <van-button round plain type="primary" size="small" @click="router.push('/home')">
          去看看新闻
        </van-button>
      </van-empty>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import { useFavoriteStore } from '../store/modules/favorite'
import { useUserStore } from '../store/user'
import { formatRelativeTime } from '../utils/time'

const router = useRouter()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()

const favorites = computed(() => favoriteStore.getFavorites)
const isLogin = computed(() => userStore.getLoginStatus)
const firstLoaded = ref(false)
const loadingMore = ref(false)

const fetchList = async (page = 1) => {
  if (!isLogin.value) return
  if (page > 1) loadingMore.value = true
  const result = await favoriteStore.getFavoriteListApi(page)
  if (page === 1) firstLoaded.value = true
  loadingMore.value = false
  if (!result.success && !result.needLogin) {
    showToast(result.message || '加载失败')
  }
}

const loadMore = () => {
  if (loadingMore.value) return
  fetchList(favoriteStore.page + 1)
}

const onClickLeft = () => router.back()
const goToLogin = () => router.push('/login')
const goToNewsDetail = (id) => router.push(`/news/detail/${id}`)

const confirmDelete = (item) => {
  showConfirmDialog({
    title: '取消收藏',
    message: '确定要取消这条收藏吗？',
    confirmButtonText: '取消收藏',
    cancelButtonText: '再想想'
  })
    .then(async () => {
      const result = await favoriteStore.removeFavoriteApi(item.id)
      if (result.success) {
        favoriteStore.removeFavorite(item.id)
        showToast('已取消收藏')
      } else {
        showToast(result.message || '操作失败')
      }
    })
    .catch(() => {})
}

const onClickClear = () => {
  showConfirmDialog({
    title: '清空收藏',
    message: '确定要清空所有收藏吗？此操作不可恢复。',
    confirmButtonText: '清空',
    cancelButtonText: '取消',
    confirmButtonColor: '#ff3b30'
  })
    .then(async () => {
      const result = await favoriteStore.clearFavoritesApi()
      if (result.success) {
        favoriteStore.favorites = []
        favoriteStore.total = 0
        favoriteStore.hasMore = false
        showToast('已清空')
      } else {
        showToast(result.message || '清空失败')
      }
    })
    .catch(() => {})
}

onMounted(() => {
  if (isLogin.value) {
    fetchList(1)
  }
})
</script>

<style scoped>
.favorite-page {
  padding-bottom: calc(32px + var(--safe-area-inset-bottom));
}

.loading-wrap,
.empty-wrap {
  padding-top: 80px;
  text-align: center;
}

.loading-text {
  margin: 0;
  font-size: 14px;
  color: var(--text-color-lighter);
}

.list {
  padding: 16px;
}

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  padding: 14px;
  cursor: pointer;
}

.thumb {
  width: 76px;
  height: 76px;
  flex-shrink: 0;
  border-radius: 12px;
  overflow: hidden;
  background-color: var(--fill-color);
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumb-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-color-lighter);
}

.info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.title {
  font-size: 16px;
  font-weight: 600;
  line-height: 1.35;
  color: var(--text-color);
}

.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 12px;
  color: var(--text-color-lighter);
}

.remove-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  flex-shrink: 0;
  padding: 0;
  border: none;
  border-radius: 50%;
  background: var(--fill-color);
  color: var(--text-color-lighter);
  cursor: pointer;
}

.list-footer {
  display: flex;
  justify-content: center;
  padding: 8px 0 4px;
}

.footer-text {
  font-size: 12px;
  color: var(--text-color-lighter);
}
</style>
