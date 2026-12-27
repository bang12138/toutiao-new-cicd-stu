<template>
  <div class="my-page">
    <header class="my-header">
      <h1 class="large-title">{{ $t('my.title') }}</h1>
    </header>

    <div class="profile-card anim-fade-up" @click="goToProfile">
      <van-image
        v-if="avatar"
        round
        width="64"
        height="64"
        :src="avatar"
        fit="cover"
      />
      <div v-else class="avatar-fallback">
        <van-icon name="user-o" size="28" />
      </div>
      <div class="profile-info">
        <template v-if="isLogin">
          <div class="name ellipsis">{{ displayName }}</div>
          <div class="bio ellipsis">{{ bioText }}</div>
        </template>
        <template v-else>
          <div class="name">{{ $t('my.notLoggedIn') }}</div>
          <div class="bio">登录后同步收藏与浏览记录</div>
        </template>
      </div>
      <van-icon v-if="isLogin" name="arrow" class="arrow" />
    </div>

    <div v-if="!isLogin" class="auth-actions anim-fade-up" style="animation-delay: 60ms">
      <van-button round block type="primary" @click="goToLogin">
        {{ $t('my.goToLogin') }}
      </van-button>
      <van-button round block plain type="primary" @click="goToRegister">
        {{ $t('my.goToRegister') }}
      </van-button>
    </div>

    <div class="menu-group card anim-fade-up" style="animation-delay: 110ms">
      <div class="menu-row" @click="goToFavorite">
        <span class="menu-icon blue"><van-icon name="star-o" /></span>
        <span class="menu-label">{{ $t('my.myFavorite') }}</span>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-row" @click="goToHistory">
        <span class="menu-icon orange"><van-icon name="clock-o" /></span>
        <span class="menu-label">{{ $t('my.browsingHistory') }}</span>
        <van-icon name="arrow" class="arrow" />
      </div>
      <div class="menu-row" @click="goToSettings">
        <span class="menu-icon gray"><van-icon name="setting-o" /></span>
        <span class="menu-label">{{ $t('my.settings') }}</span>
        <van-icon name="arrow" class="arrow" />
      </div>
    </div>

    <div v-if="isLogin" class="menu-group card anim-fade-up" style="animation-delay: 160ms">
      <div class="menu-row logout-row" @click="handleLogout">
        {{ $t('my.logout') }}
      </div>
    </div>

    <tab-bar />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showConfirmDialog, showToast } from 'vant'
import { useI18n } from 'vue-i18n'
import { useUserStore } from '../store/user'
import TabBar from '../components/TabBar.vue'

const router = useRouter()
const { t } = useI18n()
const userStore = useUserStore()

const isLogin = computed(() => userStore.getLoginStatus)
const avatar = computed(() => userStore.userInfo?.avatar || '')
const displayName = computed(() => userStore.getDisplayName || userStore.userInfo?.username || '')
const bioText = computed(
  () => userStore.getUserBio || '这个人很懒，什么都没留下'
)

const goToLogin = () => router.push('/login')
const goToRegister = () => router.push('/register')

const goToProfile = () => {
  if (isLogin.value) router.push('/profile')
}

const goToFavorite = () => {
  if (!isLogin.value) {
    showToast(t('my.goToLogin'))
    router.push('/login')
    return
  }
  router.push('/favorite')
}

const goToHistory = () => {
  if (!isLogin.value) {
    showToast(t('my.goToLogin'))
    router.push('/login')
    return
  }
  router.push('/history')
}

const goToSettings = () => router.push('/settings')

const handleLogout = () => {
  showConfirmDialog({
    title: t('my.logout'),
    message: '确定要退出登录吗？',
    confirmButtonText: t('common.confirm'),
    cancelButtonText: t('common.cancel')
  })
    .then(() => {
      userStore.logout()
      showToast('已退出登录')
    })
    .catch(() => {})
}

onMounted(async () => {
  if (isLogin.value) {
    await userStore.getUserInfoDetail()
  }
})
</script>

<style scoped>
.my-page {
  min-height: 100vh;
  padding-bottom: calc(66px + var(--safe-area-inset-bottom));
  background-color: var(--background-color);
  color: var(--text-color);
  box-sizing: border-box;
}

.my-header {
  padding: calc(20px + env(safe-area-inset-top)) 20px 12px;
}

.profile-card {
  display: flex;
  align-items: center;
  gap: 14px;
  margin: 4px 16px 0;
  padding: 20px 16px;
  background-color: var(--card-color);
  border-radius: 20px;
  cursor: pointer;
}

.avatar-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 64px;
  height: 64px;
  flex-shrink: 0;
  border-radius: 50%;
  background-color: var(--fill-color);
  color: var(--text-color-lighter);
}

.profile-info {
  flex: 1;
  min-width: 0;
}

.name {
  font-size: 20px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.bio {
  margin-top: 4px;
  font-size: 13px;
  color: var(--text-color-lighter);
}

.arrow {
  color: var(--text-color-lighter);
  font-size: 16px;
}

.auth-actions {
  display: flex;
  gap: 10px;
  padding: 16px 16px 0;
}

.auth-actions :deep(.van-button) {
  height: 44px;
  font-size: 16px;
  font-weight: 500;
}

.menu-group {
  margin: 16px 16px 0;
  padding: 0 16px;
}

.menu-row {
  display: flex;
  align-items: center;
  padding: 13px 0;
  cursor: pointer;
}

.menu-row + .menu-row {
  border-top: 1px solid var(--separator);
}

.menu-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 29px;
  height: 29px;
  margin-right: 12px;
  border-radius: 7px;
  color: #fff;
  font-size: 16px;
}

.menu-icon.blue {
  background-color: #007aff;
}

.menu-icon.orange {
  background-color: #ff9500;
}

.menu-icon.gray {
  background-color: #8e8e93;
}

.menu-label {
  flex: 1;
  font-size: 16px;
}

.logout-row {
  justify-content: center;
  color: var(--danger-color);
  font-size: 16px;
}
</style>
