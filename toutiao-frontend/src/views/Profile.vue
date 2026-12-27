<template>
  <div class="page profile-page">
    <van-nav-bar title="个人信息" left-arrow fixed @click-left="onClickLeft" />

    <div class="avatar-block anim-fade-up">
      <van-image v-if="avatar" round width="88" height="88" :src="avatar" fit="cover" />
      <div v-else class="avatar-fallback">
        <van-icon name="user-o" size="34" />
      </div>
      <button type="button" class="avatar-edit" @click="openEdit('avatar')">更换头像</button>
    </div>

    <div class="card group anim-fade-up" style="animation-delay: 60ms">
      <div class="row" @click="openEdit('nickname')">
        <span class="label">昵称</span>
        <span class="value ellipsis">{{ userInfo?.nickname || '未设置' }}</span>
        <van-icon name="arrow" />
      </div>
      <div class="row static">
        <span class="label">用户名</span>
        <span class="value">{{ userInfo?.username || '-' }}</span>
      </div>
      <div class="row static">
        <span class="label">账号 ID</span>
        <span class="value">{{ userInfo?.id ?? '-' }}</span>
      </div>
      <div class="row" @click="openEdit('bio')">
        <span class="label">个人简介</span>
        <span class="value ellipsis">{{ userInfo?.bio || '未设置' }}</span>
        <van-icon name="arrow" />
      </div>
    </div>

    <div class="card group anim-fade-up" style="animation-delay: 110ms">
      <div class="row" @click="openPassword">
        <span class="label">修改密码</span>
        <van-icon name="arrow" />
      </div>
    </div>

    <p class="page-hint">头像支持填写图片 URL 链接</p>

    <van-popup v-model:show="editVisible" position="bottom" round class="sheet">
      <div class="sheet-header">
        <button type="button" class="sheet-btn cancel" @click="editVisible = false">取消</button>
        <span class="sheet-title">{{ editTitle }}</span>
        <button type="button" class="sheet-btn" @click="saveEdit">保存</button>
      </div>
      <div class="sheet-body">
        <van-field
          v-if="editField === 'bio'"
          v-model="editValue"
          type="textarea"
          rows="3"
          autosize
          maxlength="100"
          show-word-limit
          placeholder="介绍一下自己"
          :border="false"
          class="sheet-input"
        />
        <van-field
          v-else
          v-model="editValue"
          :placeholder="editField === 'avatar' ? '请输入头像图片链接' : '请输入昵称'"
          :maxlength="editField === 'avatar' ? 500 : 20"
          :border="false"
          class="sheet-input"
        />
      </div>
    </van-popup>

    <van-popup v-model:show="passwordVisible" position="bottom" round class="sheet">
      <div class="sheet-header">
        <button type="button" class="sheet-btn cancel" @click="passwordVisible = false">取消</button>
        <span class="sheet-title">修改密码</span>
        <button type="button" class="sheet-btn" @click="submitPassword">确认</button>
      </div>
      <div class="sheet-body">
        <van-field
          v-model="oldPassword"
          type="password"
          placeholder="当前密码"
          :border="false"
          class="sheet-input"
        />
        <van-field
          v-model="newPassword"
          type="password"
          placeholder="新密码"
          :border="false"
          class="sheet-input"
        />
        <van-field
          v-model="confirmPassword"
          type="password"
          placeholder="确认新密码"
          :border="false"
          class="sheet-input"
        />
        <p class="sheet-hint">修改成功后需要重新登录</p>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  showFailToast,
  showLoadingToast,
  showSuccessToast,
  showToast
} from 'vant'
import { useUserStore } from '../store/user'

const router = useRouter()
const userStore = useUserStore()

const userInfo = computed(() => userStore.userInfo)
const avatar = computed(() => userStore.userInfo?.avatar || '')

const editVisible = ref(false)
const editField = ref('bio')
const editValue = ref('')

const editTitle = computed(
  () =>
    ({
      nickname: '修改昵称',
      avatar: '更换头像',
      bio: '个人简介'
    })[editField.value] || '编辑'
)

onMounted(async () => {
  if (!userStore.getLoginStatus) {
    router.replace('/login')
    return
  }
  const result = await userStore.getUserInfoDetail()
  if (!result.success) {
    showFailToast(result.message || '获取用户信息失败')
  }
})

const onClickLeft = () => router.back()

const openEdit = (field) => {
  editField.value = field
  const info = userStore.userInfo || {}
  if (field === 'nickname') editValue.value = info.nickname || ''
  else if (field === 'avatar') editValue.value = info.avatar || ''
  else editValue.value = info.bio || ''
  editVisible.value = true
}

const saveEdit = async () => {
  const value = editValue.value.trim()
  if (editField.value === 'nickname' && !value) {
    showToast('请输入昵称')
    return
  }
  if (editField.value === 'avatar' && value && !/^https?:\/\//i.test(value)) {
    showToast('请输入正确的图片链接')
    return
  }
  showLoadingToast({ message: '保存中...', forbidClick: true, duration: 0 })
  const result = await userStore.updateUserInfo({ [editField.value]: value })
  showToast.clear()
  if (result.success) {
    showSuccessToast('保存成功')
    editVisible.value = false
  } else {
    showFailToast(result.message || '保存失败')
  }
}

const passwordVisible = ref(false)
const oldPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')

const openPassword = () => {
  oldPassword.value = ''
  newPassword.value = ''
  confirmPassword.value = ''
  passwordVisible.value = true
}

const submitPassword = async () => {
  if (!oldPassword.value) {
    showToast('请输入当前密码')
    return
  }
  if (!newPassword.value) {
    showToast('请输入新密码')
    return
  }
  if (newPassword.value !== confirmPassword.value) {
    showToast('两次密码输入不一致')
    return
  }
  showLoadingToast({ message: '修改中...', forbidClick: true, duration: 0 })
  const result = await userStore.updatePassword(oldPassword.value, newPassword.value)
  showToast.clear()
  if (result.success) {
    showSuccessToast(result.message || '密码修改成功')
    passwordVisible.value = false
    userStore.logout()
    router.replace('/login')
  } else {
    showFailToast(result.message || '密码修改失败')
  }
}
</script>

<style scoped>
.profile-page {
  padding-bottom: calc(32px + var(--safe-area-inset-bottom));
}

.avatar-block {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 28px 16px 8px;
}

.avatar-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background-color: var(--fill-color);
  color: var(--text-color-lighter);
}

.avatar-edit {
  margin-top: 10px;
  padding: 4px;
  border: none;
  background: none;
  font-size: 14px;
  color: var(--primary-color);
  cursor: pointer;
}

.group {
  margin: 16px 16px 0;
}

.row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 16px;
  cursor: pointer;
}

.row + .row {
  border-top: 1px solid var(--separator);
}

.row.static {
  cursor: default;
}

.label {
  font-size: 16px;
  color: var(--text-color);
}

.value {
  margin-left: auto;
  max-width: 62%;
  font-size: 15px;
  color: var(--text-color-lighter);
  text-align: right;
}

.row > .van-icon {
  font-size: 16px;
  color: var(--text-color-lighter);
}

.page-hint {
  margin: 12px 20px 0;
  font-size: 12px;
  color: var(--text-color-lighter);
}
</style>
