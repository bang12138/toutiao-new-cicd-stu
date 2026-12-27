<template>
  <div class="page history-page">
    <van-nav-bar title="浏览历史" left-arrow fixed @click-left="onClickLeft">
      <template #right>
        <span v-if="isLogin && history.length" class="nav-action" @click="onClickClear">清空</span>
      </template>
    </van-nav-bar>

    <div v-if="!firstLoaded && isLogin" class="loading-wrap">
      <p class="loading-text">加载中...</p>
    </div>

    <div v-else-if="history.length" class="list">
      <div
        v-for="(item, index) in history"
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
            <span v-if="item.viewTime">浏览于 {{ formatRelativeTime(item.viewTime) }}</span>
          </div>
        </div>
        <button
          type="button"
          class="remove-btn"
          aria-label="删除记录"
          @click.stop="confirmDelete(item)"
        >
          <van-icon name="cross" size="12" />
        </button>
      </div>
      <div class="list-footer">
        <van-button
          v-if="historyStore.hasMore"
          round
          plain
          size="small"
          :loading="loadingMore"
          @click="loadMore"
        >
          加载更多
        </van-button>
        <span v-else class="footer-text">共 {{ historyStore.total || history.length }} 条记录</span>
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
      <van-empty description="暂无浏览历史" image-size="80">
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
import { useHistoryStore } from '../store/modules/history'
import { useUserStore } from '../store/user'
import { formatRelativeTime } from '../utils/time'

const router = useRouter()
const historyStore = useHistoryStore()
const userStore = useUserStore()

const history = computed(() => historyStore.getHistory)
const isLogin = computed(() => userStore.getLoginStatus)
const firstLoaded = ref(false)
const loadingMore = ref(false)

const fetchList = async (page = 1) => {
  if (!isLogin.value) return
  if (page > 1) loadingMore.value = true
  const result = await historyStore.getHistoryListApi(page)
  if (page === 1) firstLoaded.value = true
  loadingMore.value = false
  if (!result.success && !result.needLogin) {
    showToast(result.message || '加载失败')
  }
}

const loadMore = () => {
  if (loadingMore.value) return
  fetchList(historyStore.page + 1)
}

const onClickLeft = () => router.back()
const goToLogin = () => router.push('/login')
const goToNewsDetail = (id) => router.push(`/news/detail/${id}`)

const confirmDelete = (item) => {
  showConfirmDialog({
    title: '删除记录',
    message: '确定要删除这条浏览记录吗？',
    confirmButtonText: '删除',
    cancelButtonText: '取消'
  })
    .then(async () => {
      const result = await historyStore.removeHistoryApi(item.id)
      if (result.success) {
        showToast('已删除')
      } else {
        showToast(result.message || '删除失败')
      }
    })
    .catch(() => {})
}

const onClickClear = () => {
  showConfirmDialog({
    title: '清空历史',
    message: '确定要清空所有浏览历史吗？此操作不可恢复。',
    confirmButtonText: '清空',
    cancelButtonText: '取消',
    confirmButtonColor: '#ff3b30'
  })
    .then(async () => {
      const result = await historyStore.clearHistoryApi()
      if (result.success) {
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
.history-page {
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
  transition: transform 0.15s ease;
}

.item:active {
  transform: scale(0.985);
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
